"""Fingerprint the full diagnostic multiset without parity waivers."""

import gzip
import hashlib
import json
import os
import re
from collections import Counter


# Keep these spelling aliases in sync with vxc's bench/app/accept/side.go.
VXLINT_RULE_ALIASES = {
    "no-init": "gochecknoinits",
    "forbid-call": "forbidigo",
    "deny-import": "depguard",
    "import-policy": "depguard",
    "max-line-length": "lll",
    "named-result": "nonamedreturns",
    "blank-assign": "dogsled",
    "file-header": "goheader",
    "decl-groups": "grouper",
    "nolint-unused": "nolintlint",
}
FORMATTERS = {"gci", "gofmt", "gofumpt", "goimports", "golines", "swaggo"}


def staticcheck_lines(text):
    """Standalone `staticcheck -f json` prints one JSON object per line and nothing when it finds nothing."""
    rows = []
    for number, raw in enumerate(text.splitlines(), 1):
        if not raw.strip():
            continue
        try:
            item = json.loads(raw)
        except ValueError as exc:
            raise ValueError(f"staticcheck line {number} is not JSON: {exc}") from exc
        if not isinstance(item, dict) or not isinstance(item.get("location"), dict):
            raise ValueError(f"staticcheck line {number} is not a diagnostic")
        rows.append(item)
    return rows


def govet_objects(text):
    """Standalone `go vet -json` prints `# package` headers and one indented JSON object per package that has diagnostics."""
    body = "\n".join(line for line in text.splitlines() if not line.startswith("#"))
    decoder, objects, pos = json.JSONDecoder(), [], 0
    while True:
        while pos < len(body) and body[pos].isspace():
            pos += 1
        if pos >= len(body):
            return objects
        try:
            item, pos = decoder.raw_decode(body, pos)
        except ValueError as exc:
            raise ValueError(f"go vet output is not JSON: {exc}") from exc
        if not isinstance(item, dict):
            raise ValueError("go vet JSON is not an object")
        objects.append(item)


def govet_diagnostics(objects):
    seen = set()
    for obj in objects:
        for analyzers in obj.values():
            if not isinstance(analyzers, dict):
                raise ValueError("go vet JSON package is not an object")
            for analyzer, items in analyzers.items():
                if not isinstance(items, list):
                    raise ValueError(f"go vet analyzer {analyzer} failed: {items}")
                for item in items:
                    posn, message = item.get("posn"), item.get("message")
                    if not isinstance(posn, str) or not isinstance(message, str) or not message:
                        raise ValueError("go vet diagnostic without position or message")
                    parts = posn.rsplit(":", 2)
                    if len(parts) != 3 or not (parts[1].isdigit() and parts[2].isdigit()):
                        raise ValueError(f"go vet position is not file:line:column: {posn}")
                    key = (parts[0], int(parts[1]), int(parts[2]), f"{analyzer}: {message}")
                    if key not in seen:
                        seen.add(key)
                        yield key


def diagnostic_rows(data, tool):
    if tool == "govet":
        for file, line, col, message in govet_diagnostics(data):
            yield file, line, col, "govet", message
        return
    if tool == "revive":
        if data is None:
            return
        if not isinstance(data, list):
            raise ValueError("expected an array or null")
        for item in data:
            if not isinstance(item, dict):
                raise ValueError("expected a diagnostic object")
            start = (item.get("Position") or {}).get("Start") or {}
            file, line, col = (start.get(key) for key in ("Filename", "Line", "Column"))
            rule, message = item.get("RuleName"), item.get("Failure")
            if not all(isinstance(value, str) and value for value in (file, rule, message)):
                raise ValueError("missing diagnostic file, rule or message")
            if not all(type(value) is int and value >= 0 for value in (line, col)):
                raise ValueError("expected non-negative integer diagnostic positions")
            yield file, line, col, "revive", f"{rule}: {message}"
        return
    if tool == "staticcheck":
        for item in data:
            location, code, message = item["location"], item.get("code"), item.get("message")
            file, line, col = (location.get(key) for key in ("file", "line", "column"))
            if not isinstance(code, str) or not code or not isinstance(message, str) or not message:
                raise ValueError("missing diagnostic code or message")
            if code == "compile":
                yield file or "<load>", line or 0, col or 0, "typecheck", message
                continue
            if not isinstance(file, str) or not file:
                raise ValueError("missing diagnostic file")
            if not all(type(value) is int and value >= 0 for value in (line, col)):
                raise ValueError("expected non-negative integer diagnostic positions")
            yield file, line, col, "staticcheck", f"{code}: {message}"
        return
    if tool == "golangci":
        if not isinstance(data, dict) or "Issues" not in data:
            raise ValueError("golangci-lint JSON has no Issues field")
        data = data["Issues"]
    if data is None:
        return
    if not isinstance(data, list):
        raise ValueError("expected an array or null")

    for issue in data:
        if not isinstance(issue, dict):
            raise ValueError("expected a diagnostic object")
        if tool == "golangci":
            pos = issue.get("Pos")
            if not isinstance(pos, dict):
                raise ValueError("expected a diagnostic position")
            file, line, col = (pos.get(key) for key in ("Filename", "Line", "Column"))
            rule, message = issue.get("FromLinter"), issue.get("Text")
        else:
            file, line, col, rule, message = (issue.get(key) for key in ("file", "line", "col", "rule", "message"))
            if isinstance(rule, str):
                rule = VXLINT_RULE_ALIASES.get(rule, rule)
                if rule.startswith("fmt/") and rule[4:] in FORMATTERS:
                    rule = rule[4:]
        if not all(isinstance(value, str) and value for value in (file, rule, message)):
            raise ValueError("missing diagnostic file, rule or message")
        if not all(type(value) is int and value >= 0 for value in (line, col)):
            raise ValueError("expected non-negative integer diagnostic positions")
        yield file, line, col, rule, message


def parse_findings(path, tool, workdir, roots=(), archive=None):
    # Use distinct roles for roots relocated between jobs. Prefer nested roots.
    prefixes = {}
    for role, root in roots:
        if root and root != "/":
            prefixes.setdefault(os.path.normpath(root), f"<{role}>")
    ordered = sorted(prefixes, key=len, reverse=True)
    pattern = None
    if ordered:
        pattern = re.compile(
            r"(?<![\w/])(" + "|".join(map(re.escape, ordered)) + r""")(?=$|[/\s:),;\]"'])"""
        )

    def scrub(text):
        return pattern.sub(lambda match: prefixes[match[1]], text) if pattern else text

    try:
        with open(path, encoding="utf-8") as source:
            if tool == "staticcheck":
                data = staticcheck_lines(source.read())
            elif tool == "govet":
                data = govet_objects(source.read())
            else:
                data = json.load(source)
            rows = [
                (scrub(os.path.normpath(os.path.join(workdir, file))), line, col, rule, scrub(message))
                for file, line, col, rule, message in diagnostic_rows(data, tool)
            ]
    except (OSError, ValueError) as exc:
        return {
            "jsonValid": False, "findingsError": str(exc), "findings": None,
            "formatterFindings": None, "totalFindings": None, "findingsSha256": None, "byLinter": {},
        }

    by_linter = Counter(row[3] for row in rows)
    formatter_count = sum(count for rule, count in by_linter.items() if rule.split("/", 1)[0] in FORMATTERS)
    canonical = json.dumps(sorted(rows), separators=(",", ":"), ensure_ascii=True)
    if archive is not None:
        with gzip.open(archive, "wt", encoding="ascii") as output:
            output.write(canonical)
    return {
        "jsonValid": True,
        "findings": len(rows) - formatter_count,
        "formatterFindings": formatter_count,
        "totalFindings": len(rows),
        "findingsFingerprintVersion": 1,
        "findingsSha256": hashlib.sha256(canonical.encode("ascii")).hexdigest(),
        "byLinter": dict(sorted(by_linter.items())),
    }

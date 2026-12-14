#!/usr/bin/env python3
"""Import finished vxaccept-bench and vxaccept runs into the committed baselines/ and results/ trees."""
import argparse
import gzip
import hashlib
import json
import re
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GH_REPO = "versatile-labs/acceptance"


class ImportError_(Exception):
    pass


def go_dir(version):
    m = re.search(r"go(\d+\.\d+(?:\.\d+)?)", version or "")
    if not m:
        raise ImportError_(f"no Go version in {version!r}")
    return "go" + m.group(1)


def slug(repo):
    return repo.replace("/", "__")


def cloud(kernel):
    for name in ("azure", "aws", "gcp"):
        if (kernel or "").endswith("-" + name):
            return name
    return "unknown"


def repo_set_key(pairs):
    lines = sorted(f"{r}@{c}" for r, c in pairs)
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()


def load_repo_sets(root):
    sets = {}
    for f in sorted((root / "repo-sets").glob("*.jsonl")):
        rows = [json.loads(line) for line in f.read_text().splitlines() if line.strip()]
        sets[f.stem] = {r["repo"]: r["commit"] for r in rows}
    return sets


def find_repo_set(sets, repo, commit):
    names = [n for n, pins in sets.items() if pins.get(repo) == commit]
    if not names:
        raise ImportError_(f"{repo}@{commit[:12]} is in no registered repo set under repo-sets/")
    return sorted(names)[-1]


def tool_dir(record):
    tool = record["tool"]
    if tool == "golangci":
        m = re.search(r"version (\d+\.\d+\.\d+)", record.get("golangciVersion") or "")
        if not m:
            raise ImportError_("golangci record without a golangci-lint version")
        return f"golangci-lint-v{m.group(1)}", record.get("golangciSha256")
    if tool == "staticcheck":
        m = re.search(r"staticcheck (\S+)", record.get("staticcheckVersion") or "")
        if not m:
            raise ImportError_("staticcheck record without a version")
        return f"staticcheck-{m.group(1)}", record.get("staticcheckSha256")
    if tool == "revive":
        m = re.search(r"(\d+\.\d+\.\d+)", record.get("peerVersion") or "")
        if not m:
            raise ImportError_("revive record without a version")
        return f"revive-v{m.group(1)}", record.get("peerSha256")
    if tool == "govet":
        return f"govet-{go_dir(record.get('peerVersion') or record.get('runnerGoVersion'))}", record.get("peerSha256")
    raise ImportError_(f"unknown reference tool {tool!r}")


def result_label(vxc_commit, tags):
    return f"vxc-{tags.get(vxc_commit) or vxc_commit[:8]}"


def record_id(r):
    return "|".join(str(r.get(k)) for k in ("runUrl", "jobId", "run", "tool", "slot", "preset", "repo"))


def append_lines(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    seen = set()
    existing = []
    if path.exists():
        for line in path.read_text().splitlines():
            if line.strip():
                rec = json.loads(line)
                existing.append(rec)
                seen.add(record_id(rec))
    added = [r for r in records if record_id(r) not in seen]
    rows = existing + added
    rows.sort(key=lambda r: (str(r.get("measuredAt") or ""), str(r.get("runUrl")), str(r.get("run")), str(r.get("jobId")), r.get("tool"), str(r.get("slot"))))
    path.write_text("".join(json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n" for r in rows))
    return len(added)


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def merge_meta(path, update):
    meta = json.loads(path.read_text()) if path.exists() else {}
    for k, v in update.items():
        if k == "sources":
            have = meta.setdefault("sources", [])
            for s in v:
                if s not in have:
                    have.append(s)
            have.sort(key=lambda s: (s.get("kind"), str(s.get("run"))))
        elif k in meta and meta[k] != v:
            raise ImportError_(f"{path}: {k} is {meta[k]!r}, the import has {v!r}")
        else:
            meta[k] = v
    write_json(path, meta)


def gzip_bytes(data):
    return gzip.compress(data, compresslevel=9, mtime=0)


def import_bench_records(root, records, run_id, tags, sets):
    counts = {}
    groups = {}
    for r in records:
        set_name = find_repo_set(sets, r["repo"], r["commit"])
        go = go_dir(r.get("runnerGoVersion"))
        m = r.setdefault("machine", {})
        m.setdefault("cloud", cloud(m.get("kernel")))
        r.setdefault("source", {"kind": "vxaccept-bench", "run": run_id})
        if r["tool"] == "vxc":
            label = result_label(r["vxcCommit"], tags)
            base = root / "results" / label / go / set_name
            meta = {"vxcCommit": r["vxcCommit"], "tag": r.get("tag"), "go": go, "repoSet": set_name,
                    "vxlintSha256": r.get("vxlintSha256"),
                    "sources": [{"kind": "vxaccept-bench", "run": run_id, "url": r.get("runUrl")}]}
            path = base / "records.jsonl"
            meta_path = base / "RESULT.json"
        else:
            name, sha = tool_dir(r)
            base = root / "baselines" / name / go / set_name
            meta = {"tool": name, "sha256": sha, "go": go, "repoSet": set_name,
                    "sources": [{"kind": "vxaccept-bench", "run": run_id, "url": r.get("runUrl")}]}
            path = base / "timings" / f"{slug(r['repo'])}.jsonl"
            meta_path = base / "BASELINE.json"
        groups.setdefault(path, []).append(r)
        groups.setdefault(("meta", meta_path), meta)
    for key, value in groups.items():
        if isinstance(key, tuple):
            merge_meta(key[1], value)
            continue
        counts[str(key.relative_to(root))] = append_lines(key, value)
    return counts


def import_parity_cell(root, cell_dir, run_id, tags, sets):
    status = json.loads((cell_dir / "status.json").read_text())
    out = cell_dir / "out"
    side = out / "golangci.json"
    if not side.exists():
        return {}
    g = json.loads(side.read_text())
    repo, commit = g["repo"], g["commit"]
    set_name = find_repo_set(sets, repo, commit)
    inputs = g.get("inputs") or {}
    go = go_dir(_header_value(cell_dir, "go version") or inputs.get("go"))
    tool = next((t for t in g.get("tools") or [] if t.get("name") == "golangci-lint"), {})
    m = re.search(r"version (\d+\.\d+\.\d+)", tool.get("version") or "")
    if not m:
        raise ImportError_(f"{cell_dir}: golangci side without a golangci-lint version")
    name = f"golangci-lint-v{m.group(1)}"
    sha = _header_sha(cell_dir)
    base = root / "baselines" / name / go / set_name
    dest = base / "findings" / f"{slug(repo)}.json.gz"
    data = side.read_bytes()
    written = {}
    meta_path = base / "BASELINE.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    stored = meta.get("findings", {}).get(slug(repo))
    if dest.exists() and stored and stored["run"] >= run_id:
        old = json.loads(gzip.decompress(dest.read_bytes()))
        if _lint_identity(old) != _lint_identity(g) and stored["run"] != run_id:
            conflict = {"repo": repo, "kept": stored["run"], "dropped": run_id,
                        "sameHarness": (old.get("inputs") or {}).get("harness") == inputs.get("harness")}
            meta.setdefault("findingsConflicts", [])
            if conflict not in meta["findingsConflicts"]:
                meta["findingsConflicts"].append(conflict)
    else:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(gzip_bytes(data))
        meta.setdefault("findings", {})[slug(repo)] = {"run": run_id, "harness": inputs.get("harness")}
        written[str(dest.relative_to(root))] = 1
    if meta:
        write_json(meta_path, meta)
    merge_meta(meta_path, {"tool": name, "sha256": sha, "go": go, "repoSet": set_name,
                           "sources": [{"kind": "vxaccept", "run": run_id}]})
    label = result_label(status["vxcCommit"], tags)
    rbase = root / "results" / label / go / set_name
    line = {"repo": repo, "commit": commit, "class": status.get("class"), "reason": status.get("reason"),
            "verdicts": status.get("verdicts"), "ranOn": status.get("ranOn"), "tag": status.get("tag"),
            "runUrl": f"https://github.com/{GH_REPO}/actions/runs/{run_id}", "run": run_id, "jobId": None,
            "tool": "parity", "slot": None, "preset": None, "machine": _header_machine(cell_dir)}
    written[str((rbase / "parity.jsonl").relative_to(root))] = append_lines(rbase / "parity.jsonl", [line])
    comparisons = []
    for p in ("vxc-readthrough", "vxc-migrate"):
        f = out / f"comparison-{p}.json"
        if f.exists():
            comparisons.append({"repo": repo, "run": run_id, "runUrl": line["runUrl"], "jobId": None,
                                "tool": f"compare:{p}", "slot": None, "preset": None,
                                "comparison": json.loads(f.read_text())})
    if comparisons:
        key = str((rbase / "parity-comparisons.jsonl").relative_to(root))
        written[key] = append_lines(rbase / "parity-comparisons.jsonl", comparisons)
    merge_meta(rbase / "RESULT.json", {"vxcCommit": status["vxcCommit"], "tag": status.get("tag"), "go": go,
                                       "repoSet": set_name, "sources": [{"kind": "vxaccept", "run": run_id}]})
    written["result"] = str(rbase)
    return written


def _lint_identity(side):
    lint = side.get("lint") or {}
    return json.dumps(lint.get("findings", lint), sort_keys=True)


def _header(cell_dir):
    f = cell_dir / "header.txt"
    return f.read_text(errors="replace") if f.exists() else ""


def _header_value(cell_dir, key):
    for line in _header(cell_dir).splitlines():
        if line.strip().startswith(key):
            return line
    return ""


def _header_sha(cell_dir):
    m = re.search(r"golangci-lint build: \S+ sha256 ([0-9a-f]{64})", _header(cell_dir))
    return m.group(1) if m else None


def _header_machine(cell_dir):
    h = _header(cell_dir)
    m = {}
    c = re.search(r"cpus:\s+(\d+)\s+(.+)", h)
    if c:
        m["vcpus"], m["cpuModel"] = int(c.group(1)), c.group(2).strip()
    i = re.search(r"image:\s+(\S+)\s+(\S+)\s+kernel:\s+(\S+)", h)
    if i:
        m["imageOS"], m["imageVersion"], m["kernel"] = i.group(1), i.group(2), i.group(3)
        m["cloud"] = cloud(i.group(3))
    return m


def promoted(root):
    """Maps each measured vxc commit whose result was promoted to a release (result_promote.py) to that tag."""
    out = {}
    for meta in (root / "results").glob("*/*/*/RESULT.json"):
        rel = json.loads(meta.read_text()).get("release")
        if rel:
            out[rel["measuredCommit"]] = rel["tag"]
    return out


def result_dir(root, r, tags, sets):
    return root / "results" / result_label(r["vxcCommit"], tags) / go_dir(r.get("runnerGoVersion")) / find_repo_set(sets, r["repo"], r["commit"])


def copy_report(src, dest):
    if src.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(src.read_bytes())


def vxc_tags():
    try:
        out = subprocess.run(["git", "ls-remote", "--tags", "https://github.com/versatile-sh/vxc.git"],
                             capture_output=True, text=True, check=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError):
        return {}
    tags = {}
    for line in out.splitlines():
        sha, ref = line.split("\t")
        name = ref.removeprefix("refs/tags/").removesuffix("^{}")
        if re.fullmatch(r"v\d+\.\d+\.\d+", name):
            tags[sha] = name
    return tags


def download(run_id, cache, pattern):
    dest = cache / str(run_id)
    if not dest.exists() or not any(dest.iterdir()):
        dest.mkdir(parents=True, exist_ok=True)
        subprocess.run(["gh", "run", "download", str(run_id), "-R", GH_REPO, "-p", pattern, "-D", str(dest)], check=True)
    return dest


def history(root):
    rows = []
    for meta in sorted((root / "results").glob("*/*/*/RESULT.json")):
        m = json.loads(meta.read_text())
        base = meta.parent
        classes = {}
        p = base / "parity.jsonl"
        if p.exists():
            seen = {}
            for line in p.read_text().splitlines():
                r = json.loads(line)
                seen[r["repo"]] = r["class"]
            for c in seen.values():
                classes[c] = classes.get(c, 0) + 1
        bench = sorted({s["run"] for s in m.get("sources", []) if s["kind"] == "vxaccept-bench"})
        parity = sorted({s["run"] for s in m.get("sources", []) if s["kind"] == "vxaccept"})
        rows.append((base.relative_to(root / "results"), m, classes, bench, parity))
    lines = ["# Results history", "",
             "Generated by `scripts/vxaccept/baseline_import.py`; do not edit.", "",
             "| Result | vxc commit measured | Go | Repository set | Parity classes | Bench runs | Parity runs |",
             "|---|---|---|---|---|---|---|"]
    for path, m, classes, bench, parity in rows:
        cls = ", ".join(f"{k} {v}" for k, v in sorted(classes.items())) or "-"
        link = lambda ids: " ".join(f"[{i}](https://github.com/{GH_REPO}/actions/runs/{i})" for i in ids) or "-"
        rel = m.get("release")
        measured = f"`{m['vxcCommit'][:12]}`" + (f" ({rel['commitsAfter']} docs-only commits before {rel['tag']})" if rel and rel["commitsAfter"] else "")
        lines.append(f"| [`{path}`]({path}) | {measured} | {m['go']} | {m['repoSet']} | {cls} | {link(bench)} | {link(parity)} |")
    (root / "results" / "HISTORY.md").write_text("\n".join(lines) + "\n")


def extract_repo_set(cache, tag, name, root):
    dest = root / "repo-sets" / f"{name}.jsonl"
    if dest.exists():
        return
    arch = cache / f"{tag}-accept.tar.gz"
    if not arch.exists():
        subprocess.run(["gh", "release", "download", tag, "-R", GH_REPO, "-p", "accept.tar.gz", "-O", str(arch)], check=True)
    with tarfile.open(arch) as t:
        member = next(m for m in t.getmembers() if m.name.endswith("repos.jsonl"))
        rows = [json.loads(line) for line in t.extractfile(member).read().decode().splitlines() if line.strip()]
    keep = ("repo", "commit", "dir", "config", "configVersion", "goVersion", "stars")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("".join(json.dumps({k: r[k] for k in keep if k in r}, sort_keys=True) + "\n" for r in rows))


def add(total, counts):
    for k, v in counts.items():
        total[k] = total.get(k, 0) + v


def import_bench_dir(root, d, run, tags, sets):
    f = next(Path(d).rglob("all-records.json"))
    records = json.loads(f.read_text())
    counts = import_bench_records(root, records, int(run), tags, sets)
    preset = next(((r.get("preset") or "own-config") for r in records), "own-config")
    for label_dir in sorted({result_dir(root, r, tags, sets) for r in records if r["tool"] == "vxc"}):
        copy_report(f.parent / "bench-report.md", label_dir / "reports" / f"bench-{preset}-{run}.md")
    return counts


def import_parity_dir(root, d, report, run, tags, sets):
    total, dirs = {}, set()
    for cell in sorted(p.parent for p in Path(d).glob("vxaccept-*/*/status.json")):
        w = import_parity_cell(root, cell, int(run), tags, sets)
        dirs.add(w.pop("result", None))
        add(total, w)
    for rd in sorted(x for x in dirs if x):
        copy_report(Path(report), Path(rd) / "reports" / f"parity-{run}.md")
    return total


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--cache", type=Path, help="where run artifacts are downloaded (needed with --bench-run, --parity-run, --repo-set)")
    ap.add_argument("--bench-run", action="append", default=[], help="vxaccept-bench run id to download and import (repeatable)")
    ap.add_argument("--parity-run", action="append", default=[], help="vxaccept run id to download and import (repeatable)")
    ap.add_argument("--bench-dir", type=Path, help="a local folder holding all-records.json and bench-report.md (needs --run-id)")
    ap.add_argument("--parity-dir", type=Path, help="a local folder holding vxaccept-<slug>/<slug>/ cells (needs --run-id)")
    ap.add_argument("--parity-report", type=Path, help="report.md of the local parity run")
    ap.add_argument("--run-id", help="the run id of --bench-dir or --parity-dir")
    ap.add_argument("--repo-set", nargs=2, metavar=("NAME", "TAG"), help="register repo-sets/NAME.jsonl from the accept/repos.jsonl of release TAG")
    args = ap.parse_args(argv)
    if (args.bench_run or args.parity_run or args.repo_set) and not args.cache:
        ap.error("--cache is needed to download runs or a release")
    if (args.bench_dir or args.parity_dir) and not args.run_id:
        ap.error("--run-id is needed with --bench-dir or --parity-dir")
    try:
        if args.repo_set:
            args.cache.mkdir(parents=True, exist_ok=True)
            extract_repo_set(args.cache, args.repo_set[1], args.repo_set[0], args.root)
        sets = load_repo_sets(args.root)
        tags = vxc_tags()
        tags.update(promoted(args.root))
        total = {}
        for run in args.bench_run:
            add(total, import_bench_dir(args.root, download(run, args.cache / "bench", "vxbench-results"), run, tags, sets))
        if args.bench_dir:
            add(total, import_bench_dir(args.root, args.bench_dir, args.run_id, tags, sets))
        for run in sorted(args.parity_run, key=int, reverse=True):
            d = download(run, args.cache / "parity", "vxaccept-*")
            add(total, import_parity_dir(args.root, d, d / "vxaccept-results" / "report.md", run, tags, sets))
        if args.parity_dir:
            add(total, import_parity_dir(args.root, args.parity_dir, args.parity_report or Path("/nonexistent"),
                                         args.run_id, tags, sets))
        history(args.root)
    except ImportError_ as e:
        print(f"baseline_import: {e}", file=sys.stderr)
        return 2
    print(f"baseline_import: {sum(total.values())} new lines or files in {sum(1 for v in total.values() if v)} paths")
    return 0


if __name__ == "__main__":
    sys.exit(main())

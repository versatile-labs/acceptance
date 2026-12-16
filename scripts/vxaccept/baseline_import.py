#!/usr/bin/env python3
"""Import benchmark timings, findings and producer provenance into baselines/ and results/."""
import argparse
import gzip
import hashlib
import json
import re
import subprocess
import sys
import tarfile
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
GH_REPO = "versatile-labs/acceptance"
MISSING_ARTIFACTS = 3
METHODS = ("vxaccept-bench/record/3",)
PROBLEMS = ("findingsProblems", "workloadProblem", "releaseProblem", "peerTraceProblems")
VXTEST_ARTIFACTS = "vxtbench-r*-*"
VXTEST_TIMINGS = f"{VXTEST_ARTIFACTS}/timings.jsonl"


class ImportError_(Exception):
    pass


class MissingArtifacts(ImportError_):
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
        return f"govet-{go_dir(record['goVersion'])}", record.get("peerSha256")
    raise ImportError_(f"unknown reference tool {tool!r}")


def result_label(vxc_commit, tags):
    return f"vxc-{tags.get(vxc_commit) or vxc_commit[:8]}"


def rejection(r):
    """Why a measured line may not become reference data, or None."""
    if r.get("schema") not in METHODS:
        return f"method {r.get('schema')!r} is not one of {', '.join(METHODS)}"
    if r.get("stored"):
        return "a stored reference reused by the run, not a measurement"
    if r.get("tool") == "govet":
        go = r.get("goVersion")
        if (not re.search(r"go\d+\.\d+", go or "") or r.get("peerVersion") != f"go vet of {go}"
                or not re.fullmatch(r"[0-9a-f]{64}", r.get("peerSha256") or "")):
            return "cannot verify the vet binary against the effective Go toolchain"
    for k in PROBLEMS:
        if r.get(k):
            return f"{k}: {str(r[k])[:120]}"
    return None


def write_lines(path, rows, *, key=None):
    """Writes one run's lines; a run already imported is left as it is."""
    if path.exists():
        return 0
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = sorted(rows, key=key or (lambda r: (r.get("repo") or "", str(r.get("run")), str(r.get("jobId")),
                                              r.get("tool") or "", str(r.get("slot")))))
    path.write_text("".join(json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n" for r in rows))
    return len(rows)


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def ensure_meta(path, want):
    """Creates a folder's identity file, or checks that the import matches it."""
    if path.exists():
        have = json.loads(path.read_text())
        for k, v in want.items():
            if k in have and have[k] != v:
                raise ImportError_(f"{path}: {k} is {have[k]!r}, the import has {v!r}")
        return
    write_json(path, want)


def gzip_bytes(data):
    return gzip.compress(data, compresslevel=9, mtime=0)


def import_bench_records(root, records, run_id, tags, sets):
    """Puts each reference line under baselines/ and each vxc line under results/, one file per run; returns lines written and lines refused."""
    groups, metas, refused = {}, {}, []
    for r in records:
        why = rejection(r)
        if why:
            refused.append({"repo": r.get("repo"), "tool": r.get("tool"), "run": r.get("run"), "reason": why})
            continue
        set_name = find_repo_set(sets, r["repo"], r["commit"])
        go = go_dir(r.get("runnerGoVersion"))
        m = r.setdefault("machine", {})
        m.setdefault("cloud", cloud(m.get("kernel")))
        r.setdefault("source", {"kind": "vxaccept-bench", "run": run_id})
        if r["tool"] == "vxc":
            base = root / "results" / result_label(r["vxcCommit"], tags) / go / set_name
            path = base / "runs" / str(run_id) / "bench-records.jsonl"
            metas[base / "RESULT.json"] = {"vxcCommit": r["vxcCommit"], "go": go, "repoSet": set_name}
        else:
            name, sha = tool_dir(r)
            base = root / "baselines" / name / go / set_name
            path = base / "timings" / f"{run_id}.jsonl"
            metas[base / "BASELINE.json"] = {"tool": name, "sha256": sha, "go": go, "repoSet": set_name,
                                             "methods": list(METHODS)}
        groups.setdefault(path, []).append(r)
    for path, meta in metas.items():
        ensure_meta(path, meta)
    counts = {str(p.relative_to(root)): write_lines(p, rows) for p, rows in groups.items()}
    return counts, refused


def import_vxtest_dir(root, directory, run_id):
    groups = {}
    for artifact in sorted(directory.glob(VXTEST_TIMINGS)):
        for line in artifact.read_text().splitlines():
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                if row["schema"] != "vxtest-bench/record/1" or row["tool"] not in ("go", "vx"):
                    raise ValueError("unexpected vxtest record schema or tool")
                go = go_dir(row["goVersion"])
            except (KeyError, TypeError, ValueError, ImportError_) as exc:
                raise ImportError_(f"{artifact}: {exc}") from exc
            path = root / "baselines" / "go-test" / go / "vxtest-bench" / "timings" / f"{run_id}.jsonl"
            groups.setdefault(path, []).append(row)
    return sum(write_lines(path, rows, key=lambda r: (r.get("repo") or "", r.get("rep", 0), r["tool"]))
               for path, rows in groups.items())


@cache
def lfs_objects(root):
    common = root / ".git"
    if common.is_file():
        common = Path(subprocess.check_output(["git", "-C", root, "rev-parse", "--path-format=absolute",
                                               "--git-common-dir"], text=True).strip())
    return common / "lfs/objects"


def read_findings(root, path):
    """Read either checked-out gzip data or the object named by a Git LFS pointer, without fetching."""
    data = path.read_bytes()
    git = root / ".git"
    if not data.startswith(LFS_VERSION) and (git.is_file() or (git / "HEAD").exists()) and committed_unchanged(root, path):
        try:
            pointer = subprocess.check_output(["git", "-C", root, "cat-file", "blob", f"HEAD:{path.relative_to(root)}"],
                                              stderr=subprocess.PIPE)
        except subprocess.CalledProcessError as exc:
            raise ValueError(f"{path}: cannot read Git LFS pointer at HEAD") from exc
        if pointer != data:
            return decode_findings(root, path, pointer, data)
    return decode_findings(root, path, data)


LFS_VERSION = b"version https://git-lfs.github.com/spec/v1"


def committed_unchanged(root, path):
    rel = str(path.relative_to(root))
    tracked = subprocess.run(["git", "-C", root, "ls-files", "--error-unmatch", "--", rel],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if tracked.returncode:
        return False
    changed = subprocess.run(["git", "-C", root, "diff-files", "--quiet", "--", rel],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return changed.returncode == 0


def decode_findings(root, path, data, smudged=None):
    if smudged is not None or data.startswith(LFS_VERSION):
        match = re.fullmatch(re.escape(LFS_VERSION) + rb"\noid sha256:([0-9a-f]{64})\nsize ([0-9]+)\n?", data)
        if not match:
            raise ValueError(f"invalid Git LFS pointer in {path}")
        oid = match.group(1).decode()
        data = smudged if smudged is not None else (lfs_objects(root) / oid[:2] / oid[2:4] / oid).read_bytes()
        if len(data) != int(match.group(2)) or hashlib.sha256(data).hexdigest() != oid:
            raise ValueError(f"{path}: Git LFS size or sha256 mismatch")
    return json.loads(gzip.decompress(data))


def parity_location(cell_dir, side, sets):
    """Resolve the tool, runner Go and registered repository set for import and shadow lookup."""
    set_name = find_repo_set(sets, side["repo"], side["commit"])
    go = go_dir(_header_value(cell_dir, "go version") or (side.get("inputs") or {}).get("go"))
    tool = next((t for t in side.get("tools") or [] if t.get("name") == "golangci-lint"), {})
    m = re.search(r"version (\d+\.\d+\.\d+)", tool.get("version") or "")
    if not m:
        raise ImportError_(f"{cell_dir}: golangci side without a golangci-lint version")
    return f"golangci-lint-v{m.group(1)}", go, set_name


def findings_paths(base, repo):
    directory = base / "findings"
    return directory / f"{slug(repo)}.json.gz", directory / f"{slug(repo)}.provenance.json"


def status_records(cell, side, status):
    records = []
    if "ci" in side:
        records.append(side["ci"])
    path = cell / "sides/golangci.status.json"
    if path.exists():
        records.append(import_object(path))
    sides = status.get("sides", {})
    if not isinstance(sides, dict):
        raise ImportError_(f"{cell}: invalid sides")
    if "golangci" in sides:
        records.append(sides["golangci"])
    if any(not isinstance(record, dict) for record in records):
        raise ImportError_(f"{cell}: invalid golangci status")
    return records


def import_parity_cell(root, cell_dir, run_id, tags, sets, preserve=None):
    status = import_object(cell_dir / "status.json")
    out = cell_dir / "out"
    side = out / "golangci.json"
    if not side.exists():
        return None
    g = import_object(side)
    records = status_records(cell_dir, g, status)
    repo, commit = g["repo"], g["commit"]
    inputs = g.get("inputs") or {}
    name, go, set_name = parity_location(cell_dir, g, sets)
    base = root / "baselines" / name / go / set_name
    ensure_meta(base / "BASELINE.json", {"tool": name, "sha256": _header_sha(cell_dir), "go": go, "repoSet": set_name,
                                         "methods": list(METHODS)})
    stored_from = None
    observed = None
    for record in records:
        for marker in ("stored", "reused"):
            if marker in record:
                source = record[marker]
                if not isinstance(source, dict) or not source or (stored_from and stored_from != source):
                    raise ImportError_(f"{cell_dir}: invalid or conflicting golangci reuse source")
                stored_from = source
        if record.get("verified") == "differs":
            lookup = record.get("lookup")
            if (not isinstance(lookup, dict) or not isinstance(lookup.get("source"), dict)
                    or not isinstance(record.get("difference"), dict)):
                raise ImportError_(f"{cell_dir}: missing golangci disagreement details")
            observed = {"repo": repo, "run": run_id, "source": lookup["source"], "difference": record["difference"]}
    conflict = None
    if not stored_from:
        from parity_reuse import reconcile

        ci = reconcile(records, g)
        conflict = _store_findings(root, base, repo, g, side.read_bytes(), run_id, inputs.get("harness"), ci)
    elif preserve is not None:
        preserve.add(findings_paths(base, repo)[1])
    if observed:
        if conflict:
            observed.update(conflict)
        conflict = observed
    label = result_label(status["vxcCommit"], tags)
    rbase = root / "results" / label / go / set_name
    ensure_meta(rbase / "RESULT.json", {"vxcCommit": status["vxcCommit"], "go": go, "repoSet": set_name})
    line = {"repo": repo, "commit": commit, "class": status.get("class"), "reason": status.get("reason"),
            "verdicts": status.get("verdicts"), "ranOn": status.get("ranOn"), "tag": status.get("tag"),
            "golangciSide": {"stored": stored_from} if stored_from else {"measured": True},
            "runUrl": f"https://github.com/{GH_REPO}/actions/runs/{run_id}", "run": run_id,
            "machine": _header_machine(cell_dir)}
    comparisons = []
    for p in ("vxc-readthrough", "vxc-migrate"):
        f = out / f"comparison-{p}.json"
        if f.exists():
            comparison = {"repo": repo, "run": run_id, "path": p, "comparison": json.loads(f.read_text())}
            if stored_from:
                comparison["golangciSide"] = line["golangciSide"]
            comparisons.append(comparison)
    return rbase, line, comparisons, conflict


def _store_findings(root, base, repo, side, data, run_id, harness, ci):
    """Keep the newest measured golangci-lint side and report any semantic disagreement."""
    dest, prov_path = findings_paths(base, repo)
    conflict = None
    native = ci.get("native", "")
    if dest.exists():
        try:
            old = read_findings(root, dest)
        except FileNotFoundError as exc:
            raise ImportError_(f"{dest}: fetch LFS objects before importing findings") from exc
        except (OSError, ValueError, EOFError) as exc:
            raise ImportError_(f"{dest}: invalid findings: {exc}") from exc
        prov = import_object(prov_path)
        if type(prov.get("run")) is not int:
            raise ImportError_(f"{prov_path}: missing or invalid run")
        if prov["run"] == run_id:
            return None
        from parity_reuse import has_failure, semantic, verification_proof

        if semantic(old) != semantic(side):
            newer, older = (run_id, prov["run"]) if run_id > prov["run"] else (prov["run"], run_id)
            conflict = {"repo": repo, "kept": newer, "dropped": older,
                        "sameHarness": (old.get("inputs") or {}).get("harness") == harness}
            if has_failure(side) and not has_failure(old):
                return dict(conflict, kept=prov["run"], dropped=run_id)
        else:
            proof = verification_proof(ci, run_id, side, old, prov)
            if proof:
                verified = prov.setdefault("verified", [])
                if not isinstance(verified, list):
                    raise ImportError_(f"{prov_path}: invalid verified list")
                if proof not in verified:
                    verified.append(proof)
                    write_json(prov_path, prov)
                return None
        if prov["run"] > run_id:
            return conflict
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(gzip_bytes(data))
    write_json(prov_path, {"repo": repo, "run": run_id, "harness": harness, "native": native,
                           "runUrl": f"https://github.com/{GH_REPO}/actions/runs/{run_id}"})
    return conflict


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
        if re.fullmatch(r"v\d+\.\d+\.\d+(?:-rc\.\d+)?", name):
            tags[sha] = name
    return tags


def download(run_id, cache, pattern):
    dest = cache / str(run_id)
    if not dest.exists() or not any(dest.iterdir()):
        dest.mkdir(parents=True, exist_ok=True)
        result = subprocess.run(["gh", "run", "download", str(run_id), "-R", GH_REPO, "-p", pattern, "-D", str(dest)],
                                stderr=subprocess.PIPE, text=True)
        if result.returncode:
            error = result.stderr.strip()
            if re.search(r"no (?:valid )?artifacts|artifact.*expired|HTTP 410", error, re.I):
                raise MissingArtifacts(f"run {run_id}: {error}")
            raise ImportError_(f"run {run_id}: download failed: {error}")
    required = {
        "vxbench-results": "**/all-records.json",
        "vxaccept-*": "vxaccept-*/*/status.json",
        VXTEST_ARTIFACTS: VXTEST_TIMINGS,
    }[pattern]
    if not any(dest.glob(required)):
        raise MissingArtifacts(f"run {run_id}: missing {required}")
    return dest


def history(root):
    rows = []
    for meta in sorted((root / "results").glob("*/*/*/RESULT.json")):
        m = json.loads(meta.read_text())
        base = meta.parent
        classes, bench, parity = {}, [], []
        for run_dir in sorted((base / "runs").glob("*"), key=lambda p: int(p.name)):
            if (run_dir / "bench-records.jsonl").exists():
                bench.append(run_dir.name)
            p = run_dir / "parity.jsonl"
            if p.exists():
                parity.append(run_dir.name)
                classes.update({json.loads(l)["repo"]: json.loads(l)["class"] for l in p.read_text().splitlines() if l.strip()})
        counts = {}
        for c in classes.values():
            counts[c] = counts.get(c, 0) + 1
        rows.append((base.relative_to(root / "results"), m, counts, bench, parity))
    lines = ["# Results history", "",
             "Generated by `scripts/vxaccept/baseline_import.py` on every import; on a merge conflict keep either side, the next import rewrites it.", "",
             "| Result | vxc commit measured | Go | Repository set | Parity classes (each repository's latest run) | Bench runs | Parity runs |",
             "|---|---|---|---|---|---|---|"]
    link = lambda ids: " ".join(f"[{i}](https://github.com/{GH_REPO}/actions/runs/{i})" for i in ids) or "-"
    for path, m, counts, bench, parity in rows:
        rel = m.get("release")
        measured = f"`{m['vxcCommit'][:12]}`" + (f" ({rel['commitsAfter']} release-only commits before {rel['tag']})" if rel and rel["commitsAfter"] else "")
        cls = ", ".join(f"{k} {v}" for k, v in sorted(counts.items())) or "-"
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


def import_bench_dir(root, d, run, tags, sets):
    f = next(Path(d).rglob("all-records.json"))
    records = json.loads(f.read_text())
    counts, refused = import_bench_records(root, records, int(run), tags, sets)
    preset = next(((r.get("preset") or "own-config") for r in records), "own-config")
    vx = [r for r in records if r["tool"] == "vxc" and not rejection(r)]
    for label_dir in sorted({root / "results" / result_label(r["vxcCommit"], tags) / go_dir(r.get("runnerGoVersion"))
                             / find_repo_set(sets, r["repo"], r["commit"]) for r in vx}):
        run_dir = label_dir / "runs" / str(run)
        copy_report(f.parent / "bench-report.md", run_dir / f"bench-{preset}.md")
        if refused:
            write_lines(run_dir / "bench-refused.jsonl", refused)
    return counts, refused


def read_optional(path):
    return json.loads(path.read_text()) if path.exists() else {}


def import_object(path):
    try:
        data = read_optional(path)
    except (OSError, ValueError) as exc:
        raise ImportError_(f"{path}: invalid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ImportError_(f"{path}: expected a JSON object")
    return data


def release_checksum(directory, filename):
    sums = directory / "SHA256SUMS"
    if sums.exists():
        match = re.search(r"^([0-9a-f]{64}) +\*?" + re.escape(filename) + r"$", sums.read_text(), re.MULTILINE)
        if match:
            return match.group(1)
    return None


def import_producers(root, directory, preserve=()):
    """Validate and stage backfills, then publish the map before any provenance that cites it."""
    path = root / "baselines/producers.json"
    producers = import_object(path)
    for binary, entry in producers.items():
        if not isinstance(entry, dict) or not entry.get("producer"):
            raise ImportError_(f"{path}: {binary} is missing its producer")
    meta_path = directory / "META.json"
    meta = import_object(meta_path)
    producer = meta.get("vxacceptProducerSha256")
    harness = release_checksum(directory, "vxaccept")
    updates = {}
    if harness and producer:
        if harness in producers and producers[harness]["producer"] != producer:
            raise ImportError_(f"{harness} already has a different vxaccept producer")
        if harness not in producers:
            for field in ("commit", "tag", "go"):
                if not meta.get(field):
                    raise ImportError_(f"{meta_path}: missing {field}")
            producers[harness] = {"producer": producer, "vxcCommit": meta["commit"], "tag": meta["tag"],
                                  "go": meta["go"], "source": "release META.json and SHA256SUMS"}
            updates[path] = producers
    if not producers:
        return
    for f in path.parent.glob("golangci-lint-*/*/*/findings/*.provenance.json"):
        prov = import_object(f)
        entry = producers.get(prov.get("harness"))
        if entry and not prov.get("producer") and f not in preserve:
            updates[f] = dict(prov, producer=entry["producer"])
    if updates:
        path.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=path.parent) as staging:
            for i, data in enumerate(updates.values()):
                write_json(Path(staging) / str(i), data)
            for i, dest in enumerate(updates):
                (Path(staging) / str(i)).replace(dest)


def import_parity_dir(root, d, report, run, tags, sets):
    per_result, total = {}, {}
    preserve = set()
    for cell in sorted(p.parent for p in Path(d).glob("vxaccept-*/*/status.json")):
        got = import_parity_cell(root, cell, int(run), tags, sets, preserve)
        if not got:
            continue
        rbase, line, comps, conflict = got
        bucket = per_result.setdefault(rbase, {"lines": [], "comps": [], "conflicts": []})
        bucket["lines"].append(line)
        bucket["comps"].extend(comps)
        if conflict:
            bucket["conflicts"].append(conflict)
    for rbase, b in per_result.items():
        run_dir = rbase / "runs" / str(run)
        total[str((run_dir / "parity.jsonl").relative_to(root))] = write_lines(run_dir / "parity.jsonl", b["lines"])
        write_lines(run_dir / "parity-comparisons.jsonl", b["comps"])
        if b["conflicts"]:
            write_lines(run_dir / "findings-conflicts.jsonl", b["conflicts"])
        copy_report(Path(report), run_dir / "parity-report.md")
        copy_report(Path(report).with_name("reuse-shadow.json"), run_dir / "reuse-shadow.json")
    import_producers(root, Path(report).parent, preserve)
    return total


def copy_report(src, dest):
    if src.exists() and not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(src.read_bytes())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--history-only", action="store_true", help="regenerate results/HISTORY.md from local results")
    ap.add_argument("--cache", type=Path, help="where run artifacts and releases are downloaded")
    ap.add_argument("--bench-run", action="append", default=[], help="vxaccept-bench run id to download and import (repeatable)")
    ap.add_argument("--parity-run", action="append", default=[], help="vxaccept run id to download and import (repeatable)")
    ap.add_argument("--vxtest-run", help="vxtest-bench run id to download and import")
    ap.add_argument("--bench-dir", type=Path, help="a local folder holding all-records.json and bench-report.md (needs --run-id)")
    ap.add_argument("--parity-dir", type=Path, help="a local folder holding vxaccept-<slug>/<slug>/ cells (needs --run-id)")
    ap.add_argument("--parity-report", type=Path, help="report.md of the local parity run")
    ap.add_argument("--vxtest-dir", type=Path, help="a local folder holding vxtbench-r*-* job artifacts (needs --run-id)")
    ap.add_argument("--run-id", help="the run id of a local artifact directory")
    ap.add_argument("--repo-set", nargs=2, metavar=("NAME", "TAG"), help="register repo-sets/NAME.jsonl from the accept/repos.jsonl of release TAG")
    args = ap.parse_args(argv)
    vxtest = args.vxtest_run or args.vxtest_dir
    other_imports = args.bench_run or args.parity_run or args.repo_set or args.bench_dir or args.parity_dir
    if args.history_only:
        if other_imports or vxtest:
            ap.error("--history-only cannot be combined with imports")
        history(args.root)
        return 0
    if (args.bench_run or args.parity_run or args.repo_set or args.vxtest_run) and not args.cache:
        ap.error("--cache is needed to download runs or a release")
    if (args.bench_dir or args.parity_dir or args.vxtest_dir) and not args.run_id:
        ap.error("--run-id is needed with a local artifact directory")
    if vxtest and (other_imports or (args.vxtest_run and args.vxtest_dir)):
        ap.error("import one vxtest run at a time")
    try:
        if vxtest:
            run = args.vxtest_run or args.run_id
            if not re.fullmatch(r"[0-9]+", run):
                raise ImportError_(f"invalid vxtest run id {run!r}")
            directory = args.vxtest_dir or download(run, args.cache / "vxtest", VXTEST_ARTIFACTS)
            written = import_vxtest_dir(args.root, directory, run)
            print(f"baseline_import: {written} new vxtest lines")
            return 0
        if args.repo_set:
            args.cache.mkdir(parents=True, exist_ok=True)
            extract_repo_set(args.cache, args.repo_set[1], args.repo_set[0], args.root)
        sets = load_repo_sets(args.root)
        tags = vxc_tags()
        tags.update(promoted(args.root))
        written, refused = 0, 0
        bench = [(download(r, args.cache / "bench", "vxbench-results"), r) for r in args.bench_run]
        if args.bench_dir:
            bench.append((args.bench_dir, args.run_id))
        for d, run in bench:
            counts, ref = import_bench_dir(args.root, d, run, tags, sets)
            written += sum(counts.values())
            refused += len(ref)
            for x in ref:
                print(f"baseline_import: run {run}: refused {x['repo']} {x['tool']}: {x['reason']}", file=sys.stderr)
        parity = [(download(r, args.cache / "parity", "vxaccept-*"), r) for r in args.parity_run]
        for d, run in parity:
            written += sum(import_parity_dir(args.root, d, d / "vxaccept-results" / "report.md", run, tags, sets).values())
        if args.parity_dir:
            report = args.parity_report or args.parity_dir / "vxaccept-results/report.md"
            written += sum(import_parity_dir(args.root, args.parity_dir, report,
                                             args.run_id, tags, sets).values())
        history(args.root)
    except MissingArtifacts as e:
        print(f"baseline_import: {e}", file=sys.stderr)
        return MISSING_ARTIFACTS
    except ImportError_ as e:
        print(f"baseline_import: {e}", file=sys.stderr)
        return 2
    print(f"baseline_import: {written} new lines, {refused} refused")
    return 0


if __name__ == "__main__":
    sys.exit(main())

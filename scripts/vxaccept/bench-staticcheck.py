#!/usr/bin/env python3
"""Summarises a vxaccept-bench run made with BENCH_PRESET=staticcheck|govet|revive: vxc against golangci-lint and against the
standalone tool of the preset (staticcheck, `go vet` as "govet", revive), called the peer below.
The finding fields named after staticcheck (staticcheckFindings, onlyStaticcheck...) hold the peer's numbers whatever the preset.

Inputs are the downloaded vxbench-* artifacts (one record.json per tool run) and the bench-summary.json of bench-aggregate.py.

Methodology (the same as bench-aggregate.py, applied to a third tool):
- A pair is two records of one job (same jobId): same pin, config, workload and edit fingerprints, same runner hardware and Go.
  A phase is paired only when both runs of the phase finished with status ok.
- Ratios are other / vxc, so above 1 means vxc used less. A repository's ratio is the median of its same-job pair ratios over the
  waves; at least MIN_PAIRS valid waves are needed.
- The tie band is the largest deviation seen in planned A/A pairs (the same tool measured twice in one job) of the two tools being
  compared, never below NOISE_FLOOR, and needs MIN_AA_PAIRS pairs from MIN_AA_REPOS repositories for each tool.
  A repository is a tie when its median ratio is inside the band, faster/slower when it is outside and every wave agrees,
  and not assessed otherwise.
- golangci-lint against vxc takes its repository set from bench-summary.json (same-work parity and vxc native execution were
  already enforced there); standalone staticcheck has no such gate, so its findings are compared and counted separately.
- Memory: "mem" is the peak of the whole process tree (cgroup memory.peak); "rss" is the largest single-process maximum
  resident set size reported by GNU time. Both are in MiB.

Usage: bench-staticcheck.py --records DIR --aggregate bench-summary.json --out DIR [--preset staticcheck] [--expected-vcpus 4] [--run-url URL]
Writes <preset>-summary.json and <preset>-report.md.
"""

import argparse
import gzip
import json
import math
import statistics
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

PHASES = ("cold", "edit", "noop")
METRICS = {"wall": "wallS", "cpu": "cpuS", "mem": "memMiB", "rss": "rssMiB"}
NOISE_FLOOR = 0.05
MIN_PAIRS = 3
MIN_AA_PAIRS = 3
MIN_AA_REPOS = 2
PEER = "staticcheck"
PAIRS = (("golangci", "vxc"), (PEER, "vxc"))
MACHINE_KEYS = ("cpuModel", "vcpus", "runnerLabel", "os", "imageOS", "imageVersion", "kernel", "ramMiB", "goMaxProcsEnv")
NOT_ASSESSED = "not assessed"


def load(path):
    with open(path, encoding="utf-8") as stream:
        return json.load(stream)


def positive(value):
    return type(value) in (int, float) and math.isfinite(value) and value > 0


def work_key(rec):
    prep = rec.get("prep") or {}
    return (rec.get("commit"), rec.get("dir"), rec.get("config"), rec.get("configVersion"), json.dumps(rec.get("env", {}), sort_keys=True),
            prep.get("configSha256"), prep.get("workloadSha256"), prep.get("editFile"), prep.get("editSha256"))


def machine_key(rec):
    machine = rec.get("machine") or {}
    return tuple(str(machine.get(k)) for k in MACHINE_KEYS) + (rec.get("goVersion"), rec.get("runnerGoVersion"))


def phase_ok(rec, phase):
    sample = rec.get(phase) or {}
    return sample.get("status") == "ok" and sample.get("jsonValid") is True and positive(sample.get("wallS"))


def execution_class(sample):
    calls, runs = sample.get("peerExecs"), sample.get("peerLintRuns")
    if type(calls) is not int or type(runs) is not int:
        return None
    return "fallback" if runs else ("peer-probe" if calls else "native")


def median(values):
    return statistics.median(values) if values else None


def geomean(values):
    values = [v for v in values if v and v > 0]
    return math.exp(sum(math.log(v) for v in values) / len(values)) if values else None


def classify(ratio, noise):
    if noise is None:
        return NOT_ASSESSED
    hi = 1.0 + max(noise, NOISE_FLOOR)
    if 1.0 / hi <= ratio <= hi:
        return "tie"
    return "vxc faster" if ratio > hi else "vxc slower"


def read_rows(path):
    try:
        with gzip.open(path, "rt", encoding="ascii") as stream:
            return json.load(stream)
    except (OSError, ValueError, EOFError):
        return None


def load_records(root, expected_vcpus):
    records = []
    for path in sorted(Path(root).rglob("record.json")):
        try:
            rec = load(path)
        except (OSError, ValueError):
            continue
        if not isinstance(rec, dict) or rec.get("schema") != "vxaccept-bench/record/3" or rec.get("preset") != PEER:
            continue
        if int((rec.get("machine") or {}).get("vcpus") or 0) != expected_vcpus:
            continue
        rec["_dir"] = path.parent
        records.append(rec)
    return records


def index(records, aggregate):
    sentinels = aggregate.get("aa", {}).get("repos", {})
    runs = aggregate["meta"]["runsRequested"]
    pins = {r["repo"]: r["commit"] for r in aggregate["repos"] if r["repo"] in sentinels}
    tools, aa = defaultdict(dict), defaultdict(lambda: defaultdict(dict))
    for rec in records:
        if rec.get("setupError") or not rec.get("jobId"):
            continue
        if rec.get("jobKind") == "tools" and rec.get("slot") == "main":
            tools[rec["repo"], rec["run"]][rec["tool"]] = rec
        elif (rec.get("jobKind") == "aa" and rec["repo"] in pins
              and rec.get("commit") == pins[rec["repo"]] and 1 <= rec["run"] <= runs):
            aa[rec["repo"], rec["tool"]][rec["run"]][rec["slot"]] = rec
    return tools, aa


def same_job(a, b):
    return (a["jobId"] == b["jobId"] and work_key(a) == work_key(b) and machine_key(a) == machine_key(b))


def metric_value(rec, phase, metric):
    value = (rec.get(phase) or {}).get(METRICS[metric])
    return value if positive(value) else None


def noise_bands(aa):
    """Largest same-job A/A deviation per tool, phase and metric."""
    devs = defaultdict(list)
    for (repo, tool), waves in aa.items():
        for run, slots in waves.items():
            main, other = slots.get("main"), slots.get("aa")
            if not main or not other or not same_job(main, other):
                continue
            for phase in PHASES:
                if not (phase_ok(main, phase) and phase_ok(other, phase)):
                    continue
                if tool == "vxc" and (execution_class(main[phase]) != "native" or execution_class(other[phase]) != "native"):
                    continue
                for metric in METRICS:
                    a, b = metric_value(main, phase, metric), metric_value(other, phase, metric)
                    if a and b:
                        devs[tool, phase, metric].append((repo, max(a / b, b / a) - 1.0))
    return devs


def band_for(devs, pair, phase, metric):
    sides = [devs.get((tool, phase, metric), []) for tool in pair]
    counts = {tool: len(v) for tool, v in zip(pair, sides)}
    repos = {tool: len({r for r, _ in v}) for tool, v in zip(pair, sides)}
    if any(counts[t] < MIN_AA_PAIRS or repos[t] < MIN_AA_REPOS for t in pair):
        return {"noise": None, "pairs": counts, "repos": repos}
    return {"noise": max(NOISE_FLOOR, *(d for v in sides for _, d in v)), "pairs": counts, "repos": repos}


def compare_repo(waves, other, phase_bands, golangci_ok):
    """waves: {run: {tool: record}}. Returns the comparison of `other` against vxc for one repository."""
    out = {"comparable": False, "reason": "", "validWaves": 0, "phases": {}}
    if other == "golangci" and not golangci_ok:
        out["reason"] = "not comparable in bench-summary.json (same-work, failure or pairing)"
        return out
    for phase in PHASES:
        pairs = []
        for run in sorted(waves):
            o, v = waves[run].get(other), waves[run].get("vxc")
            if o and v and same_job(o, v) and phase_ok(o, phase) and phase_ok(v, phase):
                pairs.append((o, v))
        if len(pairs) < MIN_PAIRS:
            out["phases"][phase] = {"reason": f"{len(pairs)} valid same-job pairs, need {MIN_PAIRS}"}
            continue
        modes = {execution_class(v[phase]) for _, v in pairs}
        if modes != {"native"}:
            out["phases"][phase] = {"reason": f"vxc did not run natively ({sorted(map(str, modes))})", "executionModes": sorted(map(str, modes))}
            continue
        block = {"waves": [o["run"] for o, _ in pairs], "executionMode": "native"}
        for metric in METRICS:
            a = [metric_value(o, phase, metric) for o, _ in pairs]
            b = [metric_value(v, phase, metric) for _, v in pairs]
            if any(x is None for x in a + b):
                block[metric] = None
                continue
            ratios = [x / y for x, y in zip(a, b)]
            ratio = median(ratios)
            band = phase_bands[phase][metric]["noise"]
            verdict = classify(ratio, band)
            if verdict in ("vxc faster", "vxc slower") and any(classify(r, band) != verdict for r in ratios):
                verdict = NOT_ASSESSED
            block[metric] = {other: median(a), "vxc": median(b), "ratio": ratio, "pairRatios": ratios, "verdict": verdict}
        out["phases"][phase] = block
    out["validWaves"] = max((len(b.get("waves", [])) for b in out["phases"].values()), default=0)
    out["comparable"] = any("waves" in b for b in out["phases"].values())
    if not out["comparable"]:
        out["reason"] = "; ".join(f"{p}: {b['reason']}" for p, b in out["phases"].items())
    return out


def overall(repo_rows, pair):
    other = pair[0]
    result = {}
    for phase in PHASES:
        result[phase] = {}
        for metric in METRICS:
            items = [(r["repo"], r[f"{other}Vsvxc"]["phases"][phase][metric]) for r in repo_rows
                     if r[f"{other}Vsvxc"]["phases"].get(phase, {}).get(metric)]
            ratios = [m["ratio"] for _, m in items]
            verdicts = [m["verdict"] for _, m in items]
            result[phase][metric] = {
                "repos": len(ratios),
                "medianRatio": median(ratios), "geomeanRatio": geomean(ratios), "minRatio": min(ratios, default=None), "maxRatio": max(ratios, default=None),
                "medianOther": median([m[other] for _, m in items]), "medianVxc": median([m["vxc"] for _, m in items]),
                "vxcFaster": verdicts.count("vxc faster"), "tie": verdicts.count("tie"),
                "vxcSlower": verdicts.count("vxc slower"), "notAssessed": verdicts.count(NOT_ASSESSED),
                "vxcSlowerRepos": sorted(repo for repo, m in items if m["verdict"] == "vxc slower"),
                "vxcRatioBelowOne": sorted(repo for repo, m in items if m["ratio"] < 1.0),
            }
    return result


def parity(tools_index):
    """Finding-level comparison of the standalone peer with vxc, on the cold phase of the first wave that has both."""
    out = {}
    for repo in sorted({r for r, _ in tools_index}):
        for run in sorted(r for rr, r in tools_index if rr == repo):
            job = tools_index[repo, run]
            sc, vx, gl = job.get(PEER), job.get("vxc"), job.get("golangci")
            if not (sc and vx and phase_ok(sc, "cold") and phase_ok(vx, "cold")):
                continue
            sc_rows, vx_rows = read_rows(sc["_dir"] / "cold.findings.json.gz"), read_rows(vx["_dir"] / "cold.findings.json.gz")
            if sc_rows is None or vx_rows is None:
                continue
            key = lambda r: (r[0], r[1], r[2], r[4])  # noqa: E731
            sc_set, vx_all = {key(r) for r in sc_rows}, {key(r) for r in vx_rows}
            vx_qf = {k for k in vx_all if k[3].startswith("QF")}
            vx_set = vx_all - vx_qf
            near = None
            try:
                near = {(f, ln) for f, ln, _ in load(sc["_dir"] / "cold.nolint-near.json")}
            except (OSError, ValueError):
                pass
            only_sc = sc_set - vx_set
            only_vx = vx_set - sc_set
            near_nolint = sum(1 for k in only_sc if near is not None and (k[0].removeprefix("<REPO>/"), k[1]) in near)
            lenient_sc = {(k[0], k[1], k[3].split(":", 1)[0]) for k in sc_set}
            lenient_vx = {(k[0], k[1], k[3].split(":", 1)[0]) for k in vx_set}
            row = {
                "wave": run, "staticcheckFindings": len(sc_rows), "vxcFindings": len(vx_rows), "vxcQuickfixFindings": len(vx_qf),
                "vxcFindingsWithoutQF": len(vx_set), "identicalSets": sc_set == vx_set,
                "identicalFileLineCheck": lenient_sc == lenient_vx,
                "onlyStaticcheck": len(only_sc), "onlyStaticcheckNearNolint": near_nolint,
                "onlyStaticcheckOther": len(only_sc) - near_nolint, "onlyVxcWithoutQF": len(only_vx),
                "onlyStaticcheckOtherSample": sorted(k for k in only_sc if near is None or (k[0].removeprefix("<REPO>/"), k[1]) not in near)[:3],
                "onlyVxcSample": sorted(only_vx)[:3],
            }
            if gl and phase_ok(gl, "cold"):
                row["golangciFindings"] = (gl.get("cold") or {}).get("totalFindings")
                row["vxcEqualsGolangci"] = (gl["cold"].get("findingsSha256") == vx["cold"].get("findingsSha256"))
            stable = all(
                (tools_index[repo, r].get(PEER) or {}).get("cold", {}).get("findingsSha256") == sc["cold"].get("findingsSha256")
                for rr, r in tools_index if rr == repo and tools_index[repo, r].get(PEER) and phase_ok(tools_index[repo, r][PEER], "cold"))
            row["staticcheckStableAcrossWaves"] = stable
            out[repo] = row
            break
    return out


def golangci_vs_vxc_parity(tools_index):
    out = {}
    for repo in sorted({r for r, _ in tools_index}):
        for run in sorted(r for rr, r in tools_index if rr == repo):
            gl, vx = tools_index[repo, run].get("golangci"), tools_index[repo, run].get("vxc")
            if not (gl and vx and phase_ok(gl, "cold") and phase_ok(vx, "cold")):
                continue
            g, v = gl["cold"], vx["cold"]
            out[repo] = {"wave": run, "golangciFindings": g.get("totalFindings"), "vxcFindings": v.get("totalFindings"),
                         "identical": g.get("findingsSha256") == v.get("findingsSha256") and g.get("exit") == v.get("exit")}
            break
    return out


def fmt(value, digits=2):
    return "-" if value is None else f"{value:.{digits}f}"


def report(summary):
    meta, bands = summary["meta"], summary["noiseBands"]
    lines = [f"# {PEER}-only benchmark: vxc vs golangci-lint vs standalone {PEER}", "",
             f"Release `{meta['tag']}` (vxc `{meta['vxcCommit'][:12]}`), preset `{meta['preset']}`, {meta['runsRequested']} waves, "
             f"{meta['runner']}. Run: {meta.get('runUrl') or 'n/a'}", "",
             f"Tools: golangci-lint `{meta['golangciVersion']}`; standalone `{meta['peerVersion']}`; Go `{meta['goVersion']}`.", "",
             "Ratios are other / vxc (above 1: vxc used less). Per-repository ratio = median of same-job wave ratios; overall = median over repositories. "
             "Tie = inside the A/A noise band (largest A/A deviation of the two tools, at least 5%).", ""]
    for pair in PAIRS:
        name = f"{pair[0]}/vxc"
        lines += [f"## {name}", "", "| Phase | Metric | Repos | Median ratio | Geomean | Range | vxc faster / tie / slower / n.a. | Median other | Median vxc | Band |",
                  "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for phase in PHASES:
            for metric in METRICS:
                o = summary["overall"][name][phase][metric]
                band = bands[name][phase][metric]["noise"]
                lines.append(f"| {phase} | {metric} | {o['repos']} | {fmt(o['medianRatio'])}x | {fmt(o['geomeanRatio'])}x | "
                             f"{fmt(o['minRatio'])}-{fmt(o['maxRatio'])} | {o['vxcFaster']} / {o['tie']} / {o['vxcSlower']} / {o['notAssessed']} | "
                             f"{fmt(o['medianOther'], 3)} | {fmt(o['medianVxc'], 3)} | "
                             f"{'-' if band is None else f'{100 * band:.1f}%'} |")
        lines.append("")
        for phase in PHASES:
            slower = summary["overall"][name][phase]["wall"]["vxcSlowerRepos"]
            below = summary["overall"][name][phase]["wall"]["vxcRatioBelowOne"]
            lines.append(f"- {phase}: vxc slower beyond the noise band on {len(slower)} repositories{': ' + ', '.join(slower) if slower else ''}; "
                         f"wall ratio below 1 (any size) on {len(below)}{': ' + ', '.join(below) if below else ''}.")
        lines.append("")
    p = summary["parity"]
    peer_p = p[f"{PEER}VsVxc"]
    lines += ["## Parity", "",
              f"- golangci-lint vs vxc, cold findings identical: {p['golangciVsVxc']['identical']} of {p['golangciVsVxc']['checked']} repositories"
              f"{'; differing: ' + ', '.join(p['golangciVsVxc']['differing']) if p['golangciVsVxc']['differing'] else ''}.",
              f"- standalone {PEER} vs vxc{' (QF quickfix findings removed from vxc, as the standalone binary has no QF analyzers)' if PEER == 'staticcheck' else ''}: "
              f"identical on {peer_p['identical']} of {peer_p['checked']} repositories "
              f"({peer_p['staticcheckFindings']} standalone findings, {peer_p['vxcFindings']} vxc findings, "
              f"{peer_p['onlyStaticcheck']} only in the standalone tool, {peer_p['onlyVxcWithoutQF']} only in vxc); "
              f"{peer_p['onlyStaticcheckNearNolint']} of {peer_p['onlyStaticcheck']} standalone-only findings sit next to a //nolint directive "
              f"(golangci-lint and vxc honour it, standalone {PEER} does not).", ""]
    lines += ["## Not comparable", ""]
    for pair in PAIRS:
        name = f"{pair[0]}/vxc"
        bad = [(r["repo"], r[f"{pair[0]}Vsvxc"]["reason"]) for r in summary["repos"] if not r[f"{pair[0]}Vsvxc"]["comparable"]]
        lines.append(f"- {name}: {len(bad)} repositories without a comparison" + ("" if not bad else ":"))
        lines += [f"  - {repo}: {reason or 'no reason recorded'}" for repo, reason in bad[:60]]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--records", required=True, type=Path)
    ap.add_argument("--aggregate", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--expected-vcpus", type=int, default=4)
    ap.add_argument("--run-url", default="")
    ap.add_argument("--preset", default="staticcheck", choices=("staticcheck", "govet", "revive"))
    args = ap.parse_args()
    global PEER, PAIRS
    PEER = args.preset
    PAIRS = (("golangci", "vxc"), (PEER, "vxc"))

    aggregate = load(args.aggregate)
    comparable_gl = {r["repo"]: bool(r.get("comparable")) for r in aggregate.get("repos", [])}
    reasons_gl = {r["repo"]: r.get("reason", "") for r in aggregate.get("repos", [])}
    records = load_records(args.records, args.expected_vcpus)
    tools_index, aa = index(records, aggregate)
    devs = noise_bands(aa)
    bands = {f"{o}/vxc": {ph: {m: band_for(devs, (o, "vxc"), ph, m) for m in METRICS} for ph in PHASES} for o, _ in PAIRS}

    by_repo = defaultdict(dict)
    for (repo, run), job in tools_index.items():
        by_repo[repo][run] = job
    plan_repos = {r["repo"]: r for r in aggregate.get("repos", [])}
    rows = []
    for repo in sorted(set(by_repo) | set(plan_repos)):
        waves = by_repo.get(repo, {})
        row = {"repo": repo, "goFiles": (plan_repos.get(repo) or {}).get("goFiles")}
        for other, _ in PAIRS:
            row[f"{other}Vsvxc"] = compare_repo(waves, other, bands[f"{other}/vxc"], comparable_gl.get(repo, False))
            if other == "golangci" and not comparable_gl.get(repo, False):
                row["golangciVsvxc"]["reason"] = reasons_gl.get(repo) or row["golangciVsvxc"]["reason"]
        rows.append(row)

    sample = next((r for r in records), {})
    machine = sample.get("machine") or {}
    p_sc, p_gl = parity(tools_index), golangci_vs_vxc_parity(tools_index)
    summary = {
        "schema": "vxaccept-bench/staticcheck-summary/1",
        "meta": {
            "tag": aggregate["meta"]["tag"], "vxcCommit": aggregate["meta"]["vxcCommit"], "preset": PEER,
            "runsRequested": aggregate["meta"]["runsRequested"], "runUrl": args.run_url or aggregate["meta"].get("runUrl", ""),
            "golangciVersion": aggregate["meta"].get("golangciVersion") or sample.get("golangciVersion"),
            "peerVersion": next((r.get("peerVersion") or r.get("staticcheckVersion") for r in records
                                 if r.get("peerVersion") or r.get("staticcheckVersion")), None),
            "goVersion": sample.get("runnerGoVersion"),
            "runner": f"{machine.get('runnerLabel')}, {machine.get('vcpus')} vCPU, {machine.get('cpuModel')}",
            "noiseFloor": NOISE_FLOOR, "minPairs": MIN_PAIRS, "minAAPairs": MIN_AA_PAIRS, "minAARepos": MIN_AA_REPOS,
            "ratio": "other / vxc; above 1 means vxc used less",
            "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
        "noiseBands": bands,
        "overall": {f"{o}/vxc": overall(rows, (o, "vxc")) for o, _ in PAIRS},
        "parity": {
            "golangciVsVxc": {"checked": len(p_gl), "identical": sum(1 for v in p_gl.values() if v["identical"]),
                              "differing": sorted(k for k, v in p_gl.items() if not v["identical"]), "repos": p_gl},
            f"{PEER}VsVxc": {"checked": len(p_sc), "identical": sum(1 for v in p_sc.values() if v["identicalSets"]),
                                 "identicalFileLineCheck": sum(1 for v in p_sc.values() if v["identicalFileLineCheck"]),
                                 "onlyStaticcheck": sum(v["onlyStaticcheck"] for v in p_sc.values()),
                                 "onlyStaticcheckNearNolint": sum(v["onlyStaticcheckNearNolint"] for v in p_sc.values()),
                                 "onlyVxcWithoutQF": sum(v["onlyVxcWithoutQF"] for v in p_sc.values()),
                                 "staticcheckFindings": sum(v["staticcheckFindings"] for v in p_sc.values()),
                                 "vxcFindings": sum(v["vxcFindings"] for v in p_sc.values()),
                                 "vxcQuickfixFindings": sum(v["vxcQuickfixFindings"] for v in p_sc.values()), "repos": p_sc},
        },
        "repos": rows,
    }
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / f"{PEER}-summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    text = report(summary)
    (args.out / f"{PEER}-report.md").write_text(text, encoding="utf-8")
    print(f"bench-staticcheck: {sum(r['golangciVsvxc']['comparable'] for r in rows)} golangci/vxc and "
          f"{sum(r[f'{PEER}Vsvxc']['comparable'] for r in rows)} {PEER}/vxc comparable of {len(rows)} repositories", file=sys.stderr)


if __name__ == "__main__":
    main()

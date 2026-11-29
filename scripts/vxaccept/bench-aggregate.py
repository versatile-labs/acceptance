#!/usr/bin/env python3
"""Aggregates vxaccept-bench per-job records into bench-summary.json and bench-report.md.

Fairness rules enforced:
- Same work: a cell counts only if the parity run (vxc-readthrough) had verdict == "identical"
  (no failed sides) AND both tools' measured runs (cold and warm) match the parity run's lint
  exit code and findings counts, and cold == warm findings hash. Otherwise marked "not comparable"
  and excluded from medians.
- Same machine type: records CPU model, vCPU count, and RAM per job. For each repository (and
  for the A/A check), selects a single shared (cpuModel, vcpus) across both tools and excludes
  jobs that landed on a different CPU model from the medians, listing every excluded job.
  Also computes a global-modal-CPU-only cross-check across repositories.
- Order and noise: reports min, median, max; evaluates the A/A check on gohugoio/hugo (same tool
  twice across runs on the same CPU model) to determine the noise band and marks ratios within
  the noise band as ties.
"""

import argparse
import glob
import json
import math
import os
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def stats_of(values):
    vals = sorted(v for v in values if v is not None)
    if not vals:
        return None
    return {
        "n": len(vals),
        "min": round(vals[0], 4),
        "median": round(statistics.median(vals), 4),
        "max": round(vals[-1], 4),
        "values": [round(v, 4) for v in values if v is not None],
    }


def safe_ratio(a, b):
    if a is None or b is None or b <= 0:
        return None
    return round(a / b, 4)


def geo_mean(values):
    pos = [v for v in values if v is not None and v > 0]
    if not pos:
        return None
    return round(math.exp(sum(math.log(v) for v in pos) / len(pos)), 4)


def classify_ratio(ratio, noise):
    if ratio is None:
        return None
    if noise is None or noise <= 0:
        if ratio > 1.0:
            return "vxc faster"
        if ratio < 1.0:
            return "vxc slower"
        return "tie"
    hi = 1.0 + noise
    lo = 1.0 / hi
    if lo <= ratio <= hi:
        return "tie"
    if ratio > hi:
        return "vxc faster"
    return "vxc slower"


def check_record_same_work(rec, parity_entry):
    """Returns (ok, reason_str)."""
    tool = rec["tool"]
    if parity_entry is None:
        return False, "repository missing from parity summary"
    if parity_entry.get("failed"):
        return False, f"parity run failed: {', '.join(parity_entry['failed'])}"
    if parity_entry.get("verdict") != "identical":
        return False, f"parity verdict is {parity_entry.get('verdict')}"

    p_side = parity_entry.get("golangci" if tool == "golangci" else "vxc") or {}
    exp_findings = p_side.get("findings")
    exp_fmt = p_side.get("formatterFindings", 0)
    exp_exit = p_side.get("lintExit")
    exp_total = None if exp_findings is None else exp_findings + exp_fmt

    cold = rec.get("cold") or {}
    warm = rec.get("warm") or {}

    if cold.get("status") != "ok":
        return False, f"{tool} cold status={cold.get('status')} exit={cold.get('exit')}"
    if warm.get("status") != "ok":
        return False, f"{tool} warm status={warm.get('status')} exit={warm.get('exit')}"
    if not rec.get("coldWarmFindingsMatch"):
        return (
            False,
            f"{tool} cold!=warm findings (cold={cold.get('totalFindings')}/{cold.get('exit')}, "
            f"warm={warm.get('totalFindings')}/{warm.get('exit')})",
        )

    for phase_name, ph in (("cold", cold), ("warm", warm)):
        if exp_exit is not None and ph.get("exit") != exp_exit:
            return False, f"{tool} {phase_name} exit={ph.get('exit')} != parity {exp_exit}"
        if exp_total is not None and ph.get("totalFindings") != exp_total:
            return (
                False,
                f"{tool} {phase_name} totalFindings={ph.get('totalFindings')} != parity {exp_total}",
            )
        if exp_findings is not None and ph.get("findings") != exp_findings:
            return (
                False,
                f"{tool} {phase_name} findings={ph.get('findings')} != parity {exp_findings}",
            )
        if exp_fmt is not None and ph.get("formatterFindings") != exp_fmt:
            return (
                False,
                f"{tool} {phase_name} formatterFindings={ph.get('formatterFindings')} != parity {exp_fmt}",
            )

    return True, ""


def cpu_key(rec):
    m = rec.get("machine") or {}
    return (str(m.get("cpuModel") or "unknown"), int(m.get("vcpus") or 0))


def pick_shared_cpu(recs_a, recs_b, global_modal_key):
    """Picks the best (cpuModel, vcpus) present in both lists."""
    by_a = defaultdict(list)
    by_b = defaultdict(list)
    for r in recs_a:
        by_a[cpu_key(r)].append(r)
    for r in recs_b:
        by_b[cpu_key(r)].append(r)
    shared = set(by_a.keys()) & set(by_b.keys())
    if not shared:
        return None
    best = max(
        shared,
        key=lambda k: (
            min(len(by_a[k]), len(by_b[k])),
            len(by_a[k]) + len(by_b[k]),
            1 if k == global_modal_key else 0,
            k[0],
        ),
    )
    return best


def compute_phase_block(gl_recs, vx_recs, phase, noise_for_phase):
    def tool_block(recs):
        return {
            "wallS": stats_of([r[phase]["wallS"] for r in recs]),
            "cpuS": stats_of([r[phase]["cpuS"] for r in recs]),
            "rssMiB": stats_of([r[phase]["rssMiB"] for r in recs]),
        }

    gl_b = tool_block(gl_recs)
    vx_b = tool_block(vx_recs)
    ratios = {
        "wall": safe_ratio(gl_b["wallS"]["median"] if gl_b["wallS"] else None, vx_b["wallS"]["median"] if vx_b["wallS"] else None),
        "cpu": safe_ratio(gl_b["cpuS"]["median"] if gl_b["cpuS"] else None, vx_b["cpuS"]["median"] if vx_b["cpuS"] else None),
        "rss": safe_ratio(gl_b["rssMiB"]["median"] if gl_b["rssMiB"] else None, vx_b["rssMiB"]["median"] if vx_b["rssMiB"] else None),
    }
    verdicts = {
        m: classify_ratio(ratios[m], (noise_for_phase or {}).get(m))
        for m in ("wall", "cpu", "rss")
    }
    return {"golangci": gl_b, "vxc": vx_b, "ratio": ratios, "verdict": verdicts}


def compute_aa(records, parity_map, global_modal_key):
    hugo_parity = parity_map.get("gohugoio/hugo")
    result = {
        "repo": "gohugoio/hugo",
        "tools": {},
        "noiseBand": {"cold": {"wall": None, "cpu": None, "rss": None}, "warm": {"wall": None, "cpu": None, "rss": None}},
        "excludedJobs": [],
    }
    dev_buckets = {
        "cold": {"wall": [], "cpu": [], "rss": []},
        "warm": {"wall": [], "cpu": [], "rss": []},
    }

    for tool in ("golangci", "vxc"):
        t_recs = [r for r in records if r["repo"] == "gohugoio/hugo" and r["tool"] == tool]
        main_ok, aa_ok = [], []
        excluded = []
        for r in t_recs:
            ok, reason = check_record_same_work(r, hugo_parity)
            if not ok:
                excluded.append({
                    "repo": r["repo"], "run": r["run"], "tool": tool, "slot": r["slot"],
                    "reason": f"same-work failed: {reason}",
                    "cpuModel": cpu_key(r)[0], "vcpus": cpu_key(r)[1],
                })
                continue
            if r["slot"] == "main":
                main_ok.append(r)
            elif r["slot"] == "aa":
                aa_ok.append(r)

        shared_cpu = pick_shared_cpu(main_ok, aa_ok, global_modal_key)
        if shared_cpu is None:
            for r in main_ok + aa_ok:
                excluded.append({
                    "repo": r["repo"], "run": r["run"], "tool": tool, "slot": r["slot"],
                    "reason": "no shared CPU model between main and aa",
                    "cpuModel": cpu_key(r)[0], "vcpus": cpu_key(r)[1],
                })
            result["tools"][tool] = {
                "cpuModel": None, "vcpus": None, "mainRuns": 0, "aaRuns": 0,
                "cold": None, "warm": None, "excludedCount": len(excluded),
            }
            result["excludedJobs"].extend(excluded)
            continue

        m_use = sorted([r for r in main_ok if cpu_key(r) == shared_cpu], key=lambda x: x["run"])
        a_use = sorted([r for r in aa_ok if cpu_key(r) == shared_cpu], key=lambda x: x["run"])
        for r in main_ok + aa_ok:
            if cpu_key(r) != shared_cpu:
                excluded.append({
                    "repo": r["repo"], "run": r["run"], "tool": tool, "slot": r["slot"],
                    "reason": f"different CPU model (got {cpu_key(r)[0]}, selected {shared_cpu[0]})",
                    "cpuModel": cpu_key(r)[0], "vcpus": cpu_key(r)[1],
                    "ramMiB": (r.get("machine") or {}).get("ramMiB"),
                })

        # Pair by matching run number first, then pair remaining by order.
        m_by_run = {r["run"]: r for r in m_use}
        a_by_run = {r["run"]: r for r in a_use}
        pairs = []
        used_m, used_a = set(), set()
        for rn in sorted(set(m_by_run) & set(a_by_run)):
            pairs.append((m_by_run[rn], a_by_run[rn]))
            used_m.add(rn)
            used_a.add(rn)
        rem_m = [r for r in m_use if r["run"] not in used_m]
        rem_a = [r for r in a_use if r["run"] not in used_a]
        for rm, ra in zip(rem_m, rem_a):
            pairs.append((rm, ra))

        t_entry = {
            "cpuModel": shared_cpu[0],
            "vcpus": shared_cpu[1],
            "mainRuns": len(m_use),
            "aaRuns": len(a_use),
            "pairsCount": len(pairs),
            "excludedCount": len(excluded),
        }
        for phase in ("cold", "warm"):
            ph_entry = {}
            for m_key, field in (("wall", "wallS"), ("cpu", "cpuS"), ("rss", "rssMiB")):
                m_med = statistics.median([r[phase][field] for r in m_use if r[phase][field] is not None])
                a_med = statistics.median([r[phase][field] for r in a_use if r[phase][field] is not None])
                med_ratio = safe_ratio(m_med, a_med)
                pair_ratios = [
                    safe_ratio(rm[phase][field], ra[phase][field])
                    for rm, ra in pairs
                    if rm[phase][field] is not None and ra[phase][field] is not None
                ]
                pair_ratios = [x for x in pair_ratios if x is not None]
                all_r = pair_ratios if pair_ratios else ([med_ratio] if med_ratio is not None else [])
                # Symmetric relative deviation from 1.0: max(r, 1/r) - 1
                devs = [max(r, 1.0 / r) - 1.0 for r in all_r if r > 0]
                if med_ratio and med_ratio > 0:
                    devs.append(max(med_ratio, 1.0 / med_ratio) - 1.0)
                max_dev = round(max(devs), 4) if devs else None
                if max_dev is not None:
                    dev_buckets[phase][m_key].append(max_dev)
                ph_entry[m_key] = {
                    "mainMedian": round(m_med, 4),
                    "aaMedian": round(a_med, 4),
                    "medianRatio": med_ratio,
                    "pairRatios": pair_ratios,
                    "pairStats": stats_of(pair_ratios),
                    "maxDeviation": max_dev,
                }
            t_entry[phase] = ph_entry
        result["tools"][tool] = t_entry
        result["excludedJobs"].extend(excluded)

    for phase in ("cold", "warm"):
        for m_key in ("wall", "cpu", "rss"):
            vals = dev_buckets[phase][m_key]
            result["noiseBand"][phase][m_key] = round(max(vals), 4) if vals else None

    return result


def summarize_overall(repo_entries):
    comp = [r for r in repo_entries if r["comparable"]]
    out = {
        "totalRepos": len(repo_entries),
        "comparableRepos": len(comp),
        "notComparableRepos": len(repo_entries) - len(comp),
        "cpuMismatchRepos": sum(1 for r in repo_entries if not r["comparable"] and r.get("notComparableKind") == "cpu-mismatch"),
        "sameWorkMismatchRepos": sum(1 for r in repo_entries if not r["comparable"] and r.get("notComparableKind") == "same-work"),
        "missingRepos": sum(1 for r in repo_entries if not r["comparable"] and r.get("notComparableKind") == "missing"),
    }
    for phase in ("cold", "warm"):
        ph = {}
        for m_key in ("wall", "cpu", "rss"):
            ratios = [r[phase]["ratio"][m_key] for r in comp if r[phase] and r[phase]["ratio"][m_key] is not None]
            verdicts = [r[phase]["verdict"][m_key] for r in comp if r[phase] and r[phase]["verdict"][m_key] is not None]
            st = stats_of(ratios)
            ph[m_key] = {
                "stats": st,
                "geomean": geo_mean(ratios),
                "vxcFaster": sum(1 for v in verdicts if v == "vxc faster"),
                "tie": sum(1 for v in verdicts if v == "tie"),
                "vxcSlower": sum(1 for v in verdicts if v == "vxc slower"),
            }
        out[phase] = ph
    return out


def fmt_num(v, digits=1):
    if v is None:
        return "-"
    return f"{v:.{digits}f}"


def fmt_triplet(st, digits=1):
    if not st:
        return "-"
    return f"{st['min']:.{digits}f} / **{st['median']:.{digits}f}** / {st['max']:.{digits}f}"


def fmt_ratio(r, verdict=None):
    if r is None:
        return "-"
    s = f"{r:.2f}x"
    if verdict == "tie":
        s += " (tie)"
    elif verdict == "vxc slower":
        s += " (vxc slower)"
    return s


def render_markdown(summary, max_excluded_rows=None):
    lines = []
    meta = summary["meta"]
    hw = summary["hardware"]
    ov = summary["overall"]
    aa = summary["aa"]

    lines.append(f"# {summary['header']}")
    lines.append("")
    lines.append(
        f"- **Release:** `{meta['tag']}` (vxc `{meta['vxcCommit'][:12]}`) | "
        f"**Go:** `{meta['goVersion']}` | **golangci-lint:** `{meta['golangciVersion']}`"
    )
    if meta.get("runUrl"):
        lines.append(f"- **Benchmark run:** {meta['runUrl']}")
    lines.append(f"- **Parity reference:** {meta['paritySource']}")
    lines.append(
        f"- **Runner label:** `{meta['runnerLabel']}` | "
        f"**Total jobs collected:** {hw['totalJobs']} | "
        f"**Global modal CPU:** `{hw['globalModalCpuModel']}` ({hw['globalModalVcpus']} vCPU)"
    )
    lines.append("")

    # Hardware distribution
    lines.append("## Runner hardware distribution")
    lines.append("")
    lines.append("| CPU model | vCPUs | Jobs | RAM MiB (min / max) |")
    lines.append("| --- | --- | --- | --- |")
    for item in hw["cpuBreakdown"]:
        lines.append(
            f"| {item['cpuModel']} | {item['vcpus']} | {item['jobs']} | "
            f"{item['ramMiBMin']} / {item['ramMiBMax']} |"
        )
    lines.append("")

    # A/A noise check
    lines.append("## A/A noise check (`gohugoio/hugo`)")
    lines.append("")
    if any(aa["tools"].get(t, {}).get("cold") for t in ("golangci", "vxc")):
        lines.append(
            "Same tool run twice (`main` vs `aa`) on separate runners in the same wave, "
            "matched on the same CPU model. Ratios within the resulting noise band are treated as ties."
        )
        lines.append("")
        lines.append("| Tool | Phase | CPU model | Pairs | Wall ratio (med / min..max) | CPU ratio (med / min..max) | RSS ratio (med / min..max) |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- |")
        for tool in ("golangci", "vxc"):
            te = aa["tools"].get(tool) or {}
            if not te.get("cold"):
                lines.append(f"| {tool} | - | - | 0 | no same-CPU A/A pairs | - | - |")
                continue
            for phase in ("cold", "warm"):
                pe = te[phase]
                def aa_cell(m):
                    ps = pe[m]["pairStats"]
                    if ps:
                        return f"{pe[m]['medianRatio']:.3f}x ({ps['min']:.3f}..{ps['max']:.3f})"
                    return f"{fmt_num(pe[m]['medianRatio'], 3)}x"
                lines.append(
                    f"| {tool} | {phase} | {te['cpuModel']} | {te['pairsCount']} | "
                    f"{aa_cell('wall')} | {aa_cell('cpu')} | {aa_cell('rss')} |"
                )
        lines.append("")
        nb = aa["noiseBand"]
        def fmt_pct(x):
            return f"±{x * 100:.1f}%" if x is not None else "n/a"
        lines.append(
            f"**Noise band (tie threshold):** "
            f"cold wall {fmt_pct(nb['cold']['wall'])}, CPU {fmt_pct(nb['cold']['cpu'])}, RSS {fmt_pct(nb['cold']['rss'])}; "
            f"warm wall {fmt_pct(nb['warm']['wall'])}, CPU {fmt_pct(nb['warm']['cpu'])}, RSS {fmt_pct(nb['warm']['rss'])}."
        )
    else:
        lines.append("A/A check was not included or had no same-CPU pairs in this run.")
    lines.append("")

    # Overall headline
    lines.append("## Overall summary (comparable repositories only)")
    lines.append("")
    lines.append(
        f"Comparable repositories: **{ov['comparableRepos']} / {ov['totalRepos']}** "
        f"(not comparable: {ov['notComparableRepos']} — same-work: {ov['sameWorkMismatchRepos']}, "
        f"CPU mismatch: {ov['cpuMismatchRepos']}, missing: {ov['missingRepos']})."
    )
    lines.append("")
    lines.append("| Phase | Metric | Median ratio (gl/vxc) | Geomean | Min / Max | vxc faster | Tie | vxc slower |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for phase in ("cold", "warm"):
        for m_key in ("wall", "cpu", "rss"):
            b = ov[phase][m_key]
            st = b["stats"]
            if st:
                lines.append(
                    f"| {phase} | {m_key} | **{st['median']:.2f}x** | {fmt_num(b['geomean'], 2)}x | "
                    f"{st['min']:.2f}x / {st['max']:.2f}x | {b['vxcFaster']} | {b['tie']} | {b['vxcSlower']} |"
                )
            else:
                lines.append(f"| {phase} | {m_key} | - | - | - | 0 | 0 | 0 |")
    lines.append("")

    # Strict global-modal-CPU cross-check
    gmc = summary.get("globalModalCpuOnly")
    if gmc and gmc["comparableRepos"] > 0:
        lines.append(
            f"**Strict single-CPU cross-check (`{hw['globalModalCpuModel']}` only, "
            f"{gmc['comparableRepos']} repos):** "
            f"cold median wall **{fmt_num((gmc['cold']['wall']['stats'] or {}).get('median'), 2)}x**, "
            f"CPU **{fmt_num((gmc['cold']['cpu']['stats'] or {}).get('median'), 2)}x**, "
            f"RSS **{fmt_num((gmc['cold']['rss']['stats'] or {}).get('median'), 2)}x**; "
            f"warm median wall **{fmt_num((gmc['warm']['wall']['stats'] or {}).get('median'), 2)}x**, "
            f"CPU **{fmt_num((gmc['warm']['cpu']['stats'] or {}).get('median'), 2)}x**, "
            f"RSS **{fmt_num((gmc['warm']['rss']['stats'] or {}).get('median'), 2)}x**."
        )
        lines.append("")

    # Repositories where vxc is slower
    lines.append("## Repositories where vxc is slower (wall time, outside A/A noise)")
    lines.append("")
    for phase in ("cold", "warm"):
        slower = summary["slowerRepos"][phase]
        lines.append(f"### {phase.capitalize()} ({len(slower)})")
        lines.append("")
        if not slower:
            lines.append("None.")
        else:
            lines.append("| Repository | CPU model | golangci med (s) | vxc med (s) | Wall ratio | CPU ratio | RSS ratio |")
            lines.append("| --- | --- | --- | --- | --- | --- | --- |")
            for item in slower:
                lines.append(
                    f"| {item['repo']} | {item['cpuModel']} | {fmt_num(item['golangciWallMedS'], 2)} | "
                    f"{fmt_num(item['vxcWallMedS'], 2)} | {fmt_num(item['wallRatio'], 2)}x | "
                    f"{fmt_num(item['cpuRatio'], 2)}x | {fmt_num(item['rssRatio'], 2)}x |"
                )
        lines.append("")

    # Per-repository tables (cold & warm)
    for phase in ("cold", "warm"):
        lines.append(f"## Per-repository results — {phase}")
        lines.append("")
        lines.append(
            "| Repository | CPU model | N (gl/vx) | golangci wall min/med/max (s) | vxc wall min/med/max (s) | "
            "Wall ratio | CPU ratio | RSS ratio | Status |"
        )
        lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for r in summary["repos"]:
            if not r["comparable"]:
                reason = (r["reason"] or "not comparable").replace("|", "/")[:120]
                lines.append(f"| {r['repo']} | - | 0/0 | - | - | - | - | - | not comparable: {reason} |")
                continue
            p = r[phase]
            lines.append(
                f"| {r['repo']} | {r['cpuModel']} | {r['validRuns']['golangci']}/{r['validRuns']['vxc']} | "
                f"{fmt_triplet(p['golangci']['wallS'], 2)} | {fmt_triplet(p['vxc']['wallS'], 2)} | "
                f"{fmt_ratio(p['ratio']['wall'], p['verdict']['wall'])} | "
                f"{fmt_ratio(p['ratio']['cpu'], p['verdict']['cpu'])} | "
                f"{fmt_ratio(p['ratio']['rss'], p['verdict']['rss'])} | comparable |"
            )
        lines.append("")

    # Not comparable repos
    nc = summary["notComparableRepos"]
    if nc:
        lines.append(f"## Not comparable repositories ({len(nc)})")
        lines.append("")
        lines.append("| Repository | Kind | Reason |")
        lines.append("| --- | --- | --- |")
        for item in nc:
            lines.append(f"| {item['repo']} | {item['kind']} | {item['reason'].replace('|', '/')} |")
        lines.append("")

    # Excluded jobs (different CPU model)
    ex_cpu = summary["excludedCpuJobs"]
    lines.append(f"## Excluded jobs (different CPU model): {len(ex_cpu)}")
    lines.append("")
    if not ex_cpu:
        lines.append("None — every valid job matched its comparison CPU model.")
    else:
        shown = ex_cpu if max_excluded_rows is None else ex_cpu[:max_excluded_rows]
        lines.append("| Repository | Run | Tool | Slot | Job CPU model | Selected CPU model | vCPUs | RAM MiB |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
        for j in shown:
            lines.append(
                f"| {j['repo']} | {j['run']} | {j['tool']} | {j['slot']} | "
                f"{j['cpuModel']} | {j['selectedCpuModel'] or '-'} | {j['vcpus']} | {j['ramMiB']} |"
            )
        if max_excluded_rows is not None and len(ex_cpu) > max_excluded_rows:
            lines.append("")
            lines.append(f"*(Showing first {max_excluded_rows} of {len(ex_cpu)} excluded CPU jobs; full list in `bench-summary.json` and `bench-report.md`.)*")
    lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", required=True, help="Directory holding downloaded vxbench-* artifacts")
    ap.add_argument("--plan", required=True, help="Path to plan.json")
    ap.add_argument("--parity", required=True, help="Path to parity summary.json")
    ap.add_argument("--parity-source", default="unknown", help="Human-readable parity run URL or path")
    ap.add_argument("--meta", required=True, help="Path to META.json from release")
    ap.add_argument("--out", required=True, help="Output directory")
    ap.add_argument("--run-url", default="", help="URL of this workflow run")
    args = ap.parse_args()

    plan = load_json(args.plan)
    meta = load_json(args.meta)
    parity = load_json(args.parity)

    parity_map = {}
    for entry in parity.get("repos") or []:
        if entry.get("path") == "vxc-readthrough":
            parity_map[entry["repo"]] = entry

    record_paths = sorted(glob.glob(os.path.join(args.records, "**", "record.json"), recursive=True))
    records = []
    for p in record_paths:
        try:
            records.append(load_json(p))
        except Exception as exc:
            print(f"bench-aggregate: skipping unreadable {p}: {exc}", file=sys.stderr)

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "all-records.json"), "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)
        f.write("\n")

    # Hardware inventory
    cpu_counter = Counter()
    cpu_rams = defaultdict(list)
    runner_label = "ubuntu-latest"
    go_versions = Counter()
    gl_versions = Counter()
    for r in records:
        k = cpu_key(r)
        cpu_counter[k] += 1
        ram = (r.get("machine") or {}).get("ramMiB")
        if ram is not None:
            cpu_rams[k].append(ram)
        if (r.get("machine") or {}).get("runnerLabel"):
            runner_label = r["machine"]["runnerLabel"]
        if r.get("runnerGoVersion"):
            go_versions[r["runnerGoVersion"]] += 1
        if r.get("golangciVersion"):
            gl_versions[r["golangciVersion"]] += 1

    global_modal_key = cpu_counter.most_common(1)[0][0] if cpu_counter else ("unknown", 0)
    cpu_breakdown = [
        {
            "cpuModel": k[0],
            "vcpus": k[1],
            "jobs": cnt,
            "ramMiBMin": min(cpu_rams[k]) if cpu_rams[k] else None,
            "ramMiBMax": max(cpu_rams[k]) if cpu_rams[k] else None,
        }
        for k, cnt in cpu_counter.most_common()
    ]

    # A/A check on gohugoio/hugo
    aa = compute_aa(records, parity_map, global_modal_key)
    noise_band = aa["noiseBand"]

    # Group main records by repo
    by_repo = defaultdict(lambda: {"golangci": [], "vxc": []})
    for r in records:
        if r.get("slot", "main") == "main":
            by_repo[r["repo"]][r["tool"]].append(r)

    repo_entries = []
    global_modal_repo_entries = []
    excluded_cpu_jobs = []
    not_comparable_repos = []

    for rp in plan["repos"]:
        repo = rp["repo"]
        p_entry = parity_map.get(repo)
        p_info = None
        if p_entry:
            p_info = {
                "verdict": p_entry.get("verdict"),
                "failed": p_entry.get("failed") or [],
                "golangciFindings": (p_entry.get("golangci") or {}).get("findings"),
                "golangciFormatterFindings": (p_entry.get("golangci") or {}).get("formatterFindings"),
                "golangciExit": (p_entry.get("golangci") or {}).get("lintExit"),
                "vxcFindings": (p_entry.get("vxc") or {}).get("findings"),
                "vxcFormatterFindings": (p_entry.get("vxc") or {}).get("formatterFindings"),
                "vxcExit": (p_entry.get("vxc") or {}).get("lintExit"),
            }

        gl_all = sorted(by_repo[repo]["golangci"], key=lambda x: x["run"])
        vx_all = sorted(by_repo[repo]["vxc"], key=lambda x: x["run"])

        base = {
            "repo": repo,
            "slug": rp["slug"],
            "commit": rp["commit"],
            "config": rp.get("config", "none"),
            "configVersion": rp.get("configVersion", "none"),
            "goFiles": rp.get("goFiles", 0),
            "parity": p_info,
        }

        if p_entry is None:
            reason = "repository missing from parity summary"
            entry = dict(base, comparable=False, status="not comparable", notComparableKind="same-work", reason=reason,
                         cpuModel=None, vcpus=None, validRuns={"golangci": 0, "vxc": 0}, excludedRuns=[], cold=None, warm=None)
            repo_entries.append(entry)
            not_comparable_repos.append({"repo": repo, "kind": "same-work", "reason": reason})
            continue
        if p_entry.get("failed"):
            reason = f"parity run failed: {', '.join(p_entry['failed'])}"
            entry = dict(base, comparable=False, status="not comparable", notComparableKind="same-work", reason=reason,
                         cpuModel=None, vcpus=None, validRuns={"golangci": 0, "vxc": 0}, excludedRuns=[], cold=None, warm=None)
            repo_entries.append(entry)
            not_comparable_repos.append({"repo": repo, "kind": "same-work", "reason": reason})
            continue
        if p_entry.get("verdict") != "identical":
            reason = f"parity verdict is {p_entry.get('verdict')}"
            entry = dict(base, comparable=False, status="not comparable", notComparableKind="same-work", reason=reason,
                         cpuModel=None, vcpus=None, validRuns={"golangci": 0, "vxc": 0}, excludedRuns=[], cold=None, warm=None)
            repo_entries.append(entry)
            not_comparable_repos.append({"repo": repo, "kind": "same-work", "reason": reason})
            continue

        if not gl_all or not vx_all:
            reason = f"missing records (golangci={len(gl_all)}, vxc={len(vx_all)})"
            entry = dict(base, comparable=False, status="not comparable", notComparableKind="missing", reason=reason,
                         cpuModel=None, vcpus=None, validRuns={"golangci": 0, "vxc": 0}, excludedRuns=[], cold=None, warm=None)
            repo_entries.append(entry)
            not_comparable_repos.append({"repo": repo, "kind": "missing", "reason": reason})
            continue

        # Same-work check
        gl_ok, vx_ok = [], []
        sw_errors = []
        excluded_runs = []
        for r in gl_all:
            ok, reason = check_record_same_work(r, p_entry)
            if ok:
                gl_ok.append(r)
            else:
                sw_errors.append(f"run {r['run']} {reason}")
                excluded_runs.append({
                    "run": r["run"], "tool": "golangci", "slot": r.get("slot", "main"),
                    "kind": "same-work", "reason": reason,
                    "cpuModel": cpu_key(r)[0], "vcpus": cpu_key(r)[1],
                    "ramMiB": (r.get("machine") or {}).get("ramMiB"),
                })
        for r in vx_all:
            ok, reason = check_record_same_work(r, p_entry)
            if ok:
                vx_ok.append(r)
            else:
                sw_errors.append(f"run {r['run']} {reason}")
                excluded_runs.append({
                    "run": r["run"], "tool": "vxc", "slot": r.get("slot", "main"),
                    "kind": "same-work", "reason": reason,
                    "cpuModel": cpu_key(r)[0], "vcpus": cpu_key(r)[1],
                    "ramMiB": (r.get("machine") or {}).get("ramMiB"),
                })

        # Verify findings hashes are consistent across valid runs of each tool
        if len({r["cold"]["findingsSha256"] for r in gl_ok}) > 1:
            sw_errors.append("golangci findings hash differed across runs")
            gl_ok = []
        if len({r["cold"]["findingsSha256"] for r in vx_ok}) > 1:
            sw_errors.append("vxc findings hash differed across runs")
            vx_ok = []

        # Strict: if ANY run failed same-work or either side has 0 valid runs -> not comparable
        if not gl_ok or not vx_ok or sw_errors:
            reason = "; ".join(dict.fromkeys(sw_errors)) or "same-work check failed"
            entry = dict(base, comparable=False, status="not comparable", notComparableKind="same-work", reason=reason,
                         cpuModel=None, vcpus=None, validRuns={"golangci": len(gl_ok), "vxc": len(vx_ok)},
                         excludedRuns=excluded_runs, cold=None, warm=None)
            repo_entries.append(entry)
            not_comparable_repos.append({"repo": repo, "kind": "same-work", "reason": reason})
            continue

        # Same-CPU selection
        shared_cpu = pick_shared_cpu(gl_ok, vx_ok, global_modal_key)
        if shared_cpu is None:
            gl_cpus = sorted({cpu_key(r)[0] for r in gl_ok})
            vx_cpus = sorted({cpu_key(r)[0] for r in vx_ok})
            reason = f"no shared CPU model (golangci={gl_cpus}, vxc={vx_cpus})"
            for r in gl_ok + vx_ok:
                ex_item = {
                    "repo": repo, "run": r["run"], "tool": r["tool"], "slot": r.get("slot", "main"),
                    "cpuModel": cpu_key(r)[0], "selectedCpuModel": None,
                    "vcpus": cpu_key(r)[1], "ramMiB": (r.get("machine") or {}).get("ramMiB"),
                }
                excluded_cpu_jobs.append(ex_item)
                excluded_runs.append(dict(ex_item, kind="cpu-mismatch", reason=reason))
            entry = dict(base, comparable=False, status="not comparable", notComparableKind="cpu-mismatch", reason=reason,
                         cpuModel=None, vcpus=None, validRuns={"golangci": 0, "vxc": 0},
                         excludedRuns=excluded_runs, cold=None, warm=None)
            repo_entries.append(entry)
            not_comparable_repos.append({"repo": repo, "kind": "cpu-mismatch", "reason": reason})
            continue

        gl_use = [r for r in gl_ok if cpu_key(r) == shared_cpu]
        vx_use = [r for r in vx_ok if cpu_key(r) == shared_cpu]
        for r in gl_ok + vx_ok:
            if cpu_key(r) != shared_cpu:
                ex_item = {
                    "repo": repo, "run": r["run"], "tool": r["tool"], "slot": r.get("slot", "main"),
                    "cpuModel": cpu_key(r)[0], "selectedCpuModel": shared_cpu[0],
                    "vcpus": cpu_key(r)[1], "ramMiB": (r.get("machine") or {}).get("ramMiB"),
                }
                excluded_cpu_jobs.append(ex_item)
                excluded_runs.append(dict(ex_item, kind="cpu-mismatch",
                                          reason=f"different CPU model (got {cpu_key(r)[0]}, selected {shared_cpu[0]})"))

        cold_block = compute_phase_block(gl_use, vx_use, "cold", noise_band["cold"])
        warm_block = compute_phase_block(gl_use, vx_use, "warm", noise_band["warm"])

        entry = dict(
            base,
            comparable=True,
            status="comparable",
            notComparableKind=None,
            reason="",
            cpuModel=shared_cpu[0],
            vcpus=shared_cpu[1],
            validRuns={"golangci": len(gl_use), "vxc": len(vx_use)},
            excludedRuns=excluded_runs,
            cold=cold_block,
            warm=warm_block,
        )
        repo_entries.append(entry)

        # Global-modal-CPU-only cross-check entry
        gl_gm = [r for r in gl_ok if cpu_key(r) == global_modal_key]
        vx_gm = [r for r in vx_ok if cpu_key(r) == global_modal_key]
        if gl_gm and vx_gm:
            global_modal_repo_entries.append(dict(
                base,
                comparable=True,
                cold=compute_phase_block(gl_gm, vx_gm, "cold", noise_band["cold"]),
                warm=compute_phase_block(gl_gm, vx_gm, "warm", noise_band["warm"]),
            ))

    # Also include A/A-slot excluded CPU jobs (main-slot ones are already listed above)
    seen_ex = {(j["repo"], j["run"], j["tool"], j["slot"]) for j in excluded_cpu_jobs}
    for j in aa["excludedJobs"]:
        key = (j["repo"], j["run"], j["tool"], j["slot"])
        if "CPU model" in j.get("reason", "") and key not in seen_ex:
            seen_ex.add(key)
            excluded_cpu_jobs.append({
                "repo": j["repo"], "run": j["run"], "tool": j["tool"], "slot": j["slot"],
                "cpuModel": j["cpuModel"], "selectedCpuModel": aa["tools"].get(j["tool"], {}).get("cpuModel"),
                "vcpus": j["vcpus"], "ramMiB": j.get("ramMiB"),
            })

    # Slower repos (wall time, outside A/A noise)
    slower_repos = {"cold": [], "warm": []}
    for phase in ("cold", "warm"):
        for r in repo_entries:
            if not r["comparable"]:
                continue
            if r[phase]["verdict"]["wall"] == "vxc slower":
                slower_repos[phase].append({
                    "repo": r["repo"],
                    "cpuModel": r["cpuModel"],
                    "golangciWallMedS": r[phase]["golangci"]["wallS"]["median"],
                    "vxcWallMedS": r[phase]["vxc"]["wallS"]["median"],
                    "wallRatio": r[phase]["ratio"]["wall"],
                    "cpuRatio": r[phase]["ratio"]["cpu"],
                    "rssRatio": r[phase]["ratio"]["rss"],
                })
        slower_repos[phase].sort(key=lambda x: x["wallRatio"] if x["wallRatio"] is not None else 999)

    runs_req = plan["runs"]
    header = f"GitHub-hosted 4-vCPU runners, separate jobs per tool, {runs_req} runs, median; indicative"

    summary = {
        "schema": "vxaccept-bench/summary/1",
        "header": header,
        "meta": {
            "tag": meta.get("tag", ""),
            "vxcCommit": meta.get("commit", ""),
            "goVersion": go_versions.most_common(1)[0][0] if go_versions else meta.get("go", ""),
            "golangciVersion": gl_versions.most_common(1)[0][0] if gl_versions else meta.get("golangciLint", ""),
            "runsRequested": runs_req,
            "runUrl": args.run_url,
            "paritySource": args.parity_source,
            "runnerLabel": runner_label,
            "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
        "hardware": {
            "totalJobs": len(records),
            "globalModalCpuModel": global_modal_key[0],
            "globalModalVcpus": global_modal_key[1],
            "cpuBreakdown": cpu_breakdown,
        },
        "aa": aa,
        "overall": summarize_overall(repo_entries),
        "globalModalCpuOnly": summarize_overall(global_modal_repo_entries) if global_modal_repo_entries else None,
        "slowerRepos": slower_repos,
        "repos": repo_entries,
        "notComparableRepos": not_comparable_repos,
        "excludedCpuJobs": excluded_cpu_jobs,
    }

    summary_path = os.path.join(args.out, "bench-summary.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
        f.write("\n")

    full_md = render_markdown(summary)
    report_path = os.path.join(args.out, "bench-report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(full_md)

    step_summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if step_summary_path:
        md_for_step = full_md
        if len(md_for_step.encode("utf-8")) > 900_000:
            md_for_step = render_markdown(summary, max_excluded_rows=100)
        with open(step_summary_path, "a", encoding="utf-8") as f:
            f.write(md_for_step)

    print(
        f"bench-aggregate: wrote {summary_path} and {report_path} "
        f"(comparable={summary['overall']['comparableRepos']}/{summary['overall']['totalRepos']}, "
        f"excludedCpuJobs={len(excluded_cpu_jobs)})"
    )


if __name__ == "__main__":
    main()

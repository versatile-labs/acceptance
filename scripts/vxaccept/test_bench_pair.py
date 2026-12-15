#!/usr/bin/env python3
"""Same-job pairing: the plan emits one job per pair and bench-pair.sh counterbalances its two sides."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
PAIR = HERE / "bench-pair.sh"
PLAN = HERE / "bench-plan.sh"


class BenchPair(unittest.TestCase):
    def run_pair(self, root, run, kind, fail_first=False, preset=""):
        log = root / "calls.jsonl"
        fake = root / "fake-bench.sh"
        fake.write_text("""#!/bin/sh
mkdir -p "$OUT" "$WORK_ROOT" "$VXBENCH_SEED"
touch "$WORK_ROOT/marker" "$VXBENCH_SEED/marker"
printf '{"args":"%s","out":"%s","work":"%s","seed":"%s","job":"%s","kind":"%s","order":"%s","position":"%s"}\\n' \\
  "$*" "$OUT" "$WORK_ROOT" "$VXBENCH_SEED" "$VXBENCH_JOB_ID" "$VXBENCH_JOB_KIND" "$VXBENCH_JOB_ORDER" "${VXBENCH_JOB_POSITION:-}" >>"$CALLS"
[ -z "${FAIL_FIRST:-}" ] || [ "$VXBENCH_JOB_ORDER" != 1 ]
""")
        fake.chmod(0o755)
        env = {"PATH": os.environ["PATH"], "BENCH_SH": str(fake), "CALLS": str(log),
               "OUT": str(root / "out"), "WORK_ROOT": str(root / "work"),
               "GITHUB_RUN_ID": "77", "GITHUB_RUN_ATTEMPT": "2"}
        if fail_first:
            env["FAIL_FIRST"] = "1"
        if preset:
            env["BENCH_PRESET"] = preset
        result = subprocess.run(["bash", str(PAIR), "spf13/cobra", str(run), kind],
                                env=env, capture_output=True, text=True, timeout=30)
        calls = [json.loads(line) for line in log.read_text().splitlines()]
        log.unlink()
        return result, calls

    def test_tools_order_alternates_by_wave_on_one_job(self):
        expected = {1: ["golangci 1 main", "vxc 1 main"], 2: ["vxc 2 main", "golangci 2 main"],
                    3: ["golangci 3 main", "vxc 3 main"]}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for run, sides in expected.items():
                with self.subTest(run=run):
                    result, calls = self.run_pair(root, run, "tools")
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual([c["args"].removeprefix("spf13/cobra ") for c in calls], sides)
                    self.assertEqual([c["order"] for c in calls], ["1", "2"])
                    self.assertEqual({c["job"] for c in calls}, {f"77-2-r{run}-spf13__cobra-tools"})
                    self.assertEqual({c["kind"] for c in calls}, {"tools"})
                    self.assertEqual(len({c["work"] for c in calls}), 2)
                    self.assertEqual(len({c["seed"] for c in calls}), 1)
                    self.assertTrue(all(c["seed"] not in (c["work"], c["out"]) for c in calls))
                    self.assertEqual([Path(c["out"]).name for c in calls],
                                     [s.split()[0] + "-main" for s in sides])
                    self.assertFalse((root / "work").joinpath("seed").exists())

    def test_preset_adds_staticcheck_as_a_rotating_third_side_keeping_the_pair_order(self):
        expected = {
            1: ["golangci 1 main", "vxc 1 main", "staticcheck 1 main"],
            2: ["staticcheck 2 main", "vxc 2 main", "golangci 2 main"],
            3: ["golangci 3 main", "staticcheck 3 main", "vxc 3 main"],
            4: ["vxc 4 main", "golangci 4 main", "staticcheck 4 main"],
        }
        orders = {1: ["1", "2", "3"], 2: ["3", "1", "2"], 3: ["1", "3", "2"], 4: ["1", "2", "3"]}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for run, sides in expected.items():
                with self.subTest(run=run):
                    result, calls = self.run_pair(root, run, "tools", preset="staticcheck")
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual([c["args"].removeprefix("spf13/cobra ") for c in calls], sides)
                    self.assertEqual([c["order"] for c in calls], orders[run])
                    self.assertEqual([c["position"] for c in calls], ["1", "2", "3"])
                    self.assertEqual(len({c["job"] for c in calls}), 1)
                    gl, vx = (next(c for c in calls if c["args"].split()[1] == t)["order"] for t in ("golangci", "vxc"))
                    self.assertEqual((gl, vx), ("1", "2") if run % 2 else ("2", "1"))

    def test_staticcheck_control_needs_the_preset(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(["bash", str(PAIR), "x/y", "1", "aa-staticcheck"],
                                    env={"PATH": os.environ["PATH"], "OUT": tmp, "WORK_ROOT": tmp},
                                    capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 2)
            result, calls = self.run_pair(Path(tmp), 2, "aa-staticcheck", preset="staticcheck")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual([c["args"] for c in calls], ["spf13/cobra staticcheck 2 aa", "spf13/cobra staticcheck 2 main"])

    def test_aa_pairs_run_one_tool_twice_main_first_on_odd_waves(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for run, slots in ((1, ["main", "aa"]), (2, ["aa", "main"])):
                for tool in ("golangci", "vxc"):
                    with self.subTest(run=run, tool=tool):
                        result, calls = self.run_pair(root, run, f"aa-{tool}")
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual([c["args"] for c in calls],
                                         [f"spf13/cobra {tool} {run} {slot}" for slot in slots])
                        self.assertEqual({c["kind"] for c in calls}, {"aa"})
                        self.assertEqual({c["job"] for c in calls}, {f"77-2-r{run}-spf13__cobra-aa-{tool}"})

    def test_failed_first_side_still_measures_the_second_and_fails_the_job(self):
        with tempfile.TemporaryDirectory() as tmp:
            result, calls = self.run_pair(Path(tmp), 1, "tools", fail_first=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(len(calls), 2)

    def test_unknown_kind_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(["bash", str(PAIR), "x/y", "1", "golangci"],
                                    env={"PATH": os.environ["PATH"], "OUT": tmp, "WORK_ROOT": tmp},
                                    capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 2)


class BenchPlan(unittest.TestCase):
    def test_one_job_per_pair_and_aa_jobs_per_tool(self):
        with tempfile.TemporaryDirectory() as tmp:
            accept = Path(tmp) / "accept"
            accept.mkdir()
            rows = [{"repo": "spf13/cobra", "commit": "a", "goFiles": 50},
                    {"repo": "gohugoio/hugo", "commit": "h", "goFiles": 3000},
                    {"repo": "junegunn/fzf", "commit": "b", "goFiles": 60, "config": ".golangci.yml", "configVersion": "2"},
                    {"repo": "x/excluded", "commit": "c", "exclude": "reason"}]
            (accept / "repos.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
            entries = [dict(r, path="vxc-readthrough", verdict="identical") for r in rows]
            (accept / "summary.json").write_text(json.dumps({"repos": entries}))
            (accept / "source.txt").write_text("fixture")
            (accept / "source.json").write_text(json.dumps({"kind": "workflow-run", "tag": "vxaccept-test"}))
            plan = json.loads(subprocess.run(["bash", str(PLAN), tmp, "", "", "3"], check=True,
                                             env={"PATH": os.environ["PATH"], "PARITY_DIR": str(accept), "TAG": "vxaccept-test"},
                                             capture_output=True, text=True).stdout)
            self.assertEqual(plan["repos"][1]["config"], ".golangci.yml")
            self.assertEqual(plan["preset"], "")
            items = plan["wave"]["c1"]["include"]
            self.assertEqual([(i["r"], i["k"]) for i in items], [
                ("gohugoio/hugo", "tools"), ("gohugoio/hugo", "aa-golangci"), ("gohugoio/hugo", "aa-vxc"),
                ("junegunn/fzf", "tools"), ("spf13/cobra", "tools"),
                ("spf13/cobra", "aa-golangci"), ("spf13/cobra", "aa-vxc")])
            self.assertEqual(plan["waveSize"], 7)
            self.assertEqual(plan["aaIncluded"], ["gohugoio/hugo", "spf13/cobra"])
            self.assertEqual(plan["sentinels"], plan["aaIncluded"])
            self.assertEqual(plan["order"]["odd"]["tools"], ["golangci", "vxc"])
            self.assertEqual(plan["order"]["even"]["tools"], ["vxc", "golangci"])
            self.assertEqual(plan["wave"]["c2"]["include"], [])

    def test_preset_plan_replaces_config_and_adds_the_staticcheck_control(self):
        with tempfile.TemporaryDirectory() as tmp:
            accept = Path(tmp) / "accept"
            accept.mkdir()
            rows = [{"repo": "spf13/cobra", "commit": "a", "goFiles": 50, "config": ".golangci.yml", "configVersion": "1"},
                    {"repo": "gohugoio/hugo", "commit": "h"}]
            (accept / "repos.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
            plan = json.loads(subprocess.run(["bash", str(PLAN), tmp, "", "", "3", "staticcheck"], check=True,
                                             env={"PATH": os.environ["PATH"]}, capture_output=True, text=True).stdout)
            self.assertEqual([(i["r"], i["k"]) for i in plan["wave"]["c1"]["include"]], [
                ("gohugoio/hugo", "tools"), ("gohugoio/hugo", "aa-golangci"), ("gohugoio/hugo", "aa-vxc"), ("gohugoio/hugo", "aa-staticcheck"),
                ("spf13/cobra", "tools"), ("spf13/cobra", "aa-golangci"), ("spf13/cobra", "aa-vxc"), ("spf13/cobra", "aa-staticcheck")])
            self.assertEqual((plan["preset"], plan["standaloneSide"]), ("staticcheck", "staticcheck"))
            self.assertEqual((plan["repos"][1]["config"], plan["repos"][1]["configVersion"]), ("preset:staticcheck", "2"))
            self.assertEqual(plan["excluded"], [])
            self.assertIsNone(plan["paritySource"])
            self.assertFalse(plan["prefilterParity"])
            bad = subprocess.run(["bash", str(PLAN), tmp, "", "", "3", "nope"], capture_output=True, text=True)
            self.assertEqual(bad.returncode, 1)


if __name__ == "__main__":
    unittest.main()

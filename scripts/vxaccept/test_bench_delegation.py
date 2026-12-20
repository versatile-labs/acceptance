#!/usr/bin/env python3
"""Exercise the shell producer, toolchain selection and stored reuse without network."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


BENCH = Path(__file__).with_name("bench.sh").resolve()


class BenchDelegation(unittest.TestCase):
    def fixture(self, root):
        seed = root / "seed"
        seed.mkdir()
        self.run_git(seed, "init", "-q")
        (seed / "main.go").write_text("package fixture\n")
        (seed / "go.mod").write_text("module example.com/fixture\n\ngo 1.25.0\n")
        (seed / ".golangci.yaml").write_text('version: "2"\nlinters:\n  enable: [ineffassign]\n')
        (seed / "vxc.yml").write_text("lint:\n  typed: []\n  rules: {}\n")
        self.run_git(seed, "add", "main.go", "go.mod", ".golangci.yaml", "vxc.yml")
        self.run_git(seed, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.com",
                     "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-qm", "fixture")
        pin = self.run_git(seed, "rev-parse", "HEAD").strip()
        tools = root / "tools"
        accept = tools / "root/vxc/accept"
        accept.mkdir(parents=True)
        (tools / "META.json").write_text(json.dumps({"commit": "0" * 40}))
        self.executable(tools / "go", """
case "$1 ${2-}" in
  "version ") echo "go version go1.27.5 linux/amd64";;
  "env GOVERSION") echo go1.27.5;;
  "tool compile") echo 'compile version go1.27.5';;
  "env GOROOT") echo /usr/local/go;;
  "env -json") printf '%s\\n' '{"GOVERSION":"go1.27.5","GOOS":"linux","GOARCH":"amd64"}';;
  "list -deps")
    if [ "${FIXTURE_MODE:-}" = preflight ] && [ "$VXBENCH_JOB_ORDER" = 2 ]; then exit 1; fi
    printf '{"ImportPath":"example.com/fixture","Dir":"%s","GoFiles":["main.go"]}\\n' "$PWD"
    if [ -n "${FIXTURE_PACKAGE_REPORT:-}" ]; then printf '%s\\n' "$FIXTURE_PACKAGE_REPORT"; fi;;
esac
""")
        self.executable(tools / "golangci-lint", 'case "$1" in version|--version) echo "golangci-lint 2.16.0";; esac\n')
        self.executable(tools / "yq", """printf '%s\n' '{}'
""")
        self.executable(tools / "vxlint", '''
case "${FIXTURE_MODE:?}: $* " in
  configured:*" -config .golangci.yaml "*) ;;
  configured:*) echo "missing pinned golangci config" >&2; exit 2;;
  *:*" -no-config "*) ;;
  *) echo "missing no-config flag" >&2; exit 2;;
esac
case "${FIXTURE_MODE:?}" in
  probe) golangci-lint --version >/dev/null || exit 2;;
  fallback) golangci-lint --version >/dev/null && golangci-lint run || exit 2;;
  writes) echo "// unwanted modification" >> main.go;;
esac
if grep -q 'vxbench: one-file edit' main.go; then
  echo edited >> "${FIXTURE_HITS:?}"
else
  echo original >> "${FIXTURE_HITS:?}"
fi
printf '%s\n' '[]'
''')
        env = dict(os.environ, TOOLS=str(tools), TAG="fixture", RUNNER_LABEL="fixture",
                   GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0=f"url.{seed.as_uri()}.insteadOf",
                   GIT_CONFIG_VALUE_0="https://github.com/fixture/test.git")
        self.executable(tools / "fixture-time", """
echo "Elapsed (wall clock) time (h:mm:ss or m:ss): 0:01" >"$3"
shift 3
exec "$@"
""")
        env["VXBENCH_TIME"] = str(tools / "fixture-time")
        return env, pin, accept

    def test_vet_uses_the_selected_toolchain_for_hash_and_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            env, pin, accept = self.fixture(root)
            tools = Path(env["TOOLS"])
            selected = root / "selected"
            (selected / "bin").mkdir(parents=True)
            self.executable(selected / "vet", 'echo hit >>"$HITS"')
            self.executable(selected / "bin/go", """
case "$1 ${2-}" in
  "version ") echo "go version go1.27.6 linux/amd64";;
  "env GOVERSION") echo go1.27.6;;
  "env GOROOT"|"env GOTOOLDIR") echo "$SELECTED";;
  "tool compile") echo "compile version go1.27.6";;
  "env -json") echo '{"GOVERSION":"go1.27.6"}';;
  "list -deps")
    [ "$3" = -export ] || exit 90
    printf '{"ImportPath":"fixture","Dir":"%s","GoFiles":["main.go"]}' "$PWD";;
  "vet "*) exec "$SELECTED/vet";;
esac
""")
            self.executable(tools / "go", """
if [ "${GOTOOLCHAIN:-auto}" != local ]; then exec "$SELECTED/bin/go" "$@"; fi
case "$1 ${2-}" in
  "version ") echo "go version go1.27.5 linux/amd64";;
  "env GOVERSION") echo go1.27.5;;
  *) exit 1;;
esac
""")
            (accept / "repos.jsonl").write_text(json.dumps({"repo": "fixture/test", "commit": pin}))
            out = root / "out"
            env.update(OUT=str(out), WORK_ROOT=str(root / "work"), SELECTED=str(selected), HITS=str(root / "hits"),
                       BENCH_PRESET="govet", GOTOOLCHAIN="auto")
            result = subprocess.run(["bash", BENCH, "fixture/test", "govet", "1", "main"], env=env,
                                    capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            rec = json.loads((out / "record.json").read_text())
            self.assertIsNone(rec["preflight"])
            self.assertEqual(rec["peerVersion"], "go vet of go version go1.27.6 linux/amd64")
            self.assertEqual(rec["peerSha256"], hashlib.sha256((selected / "vet").read_bytes()).hexdigest())
            self.assertEqual((root / "hits").read_text().splitlines(), ["hit"] * 3)

    def track_pre_cache(self, tools):
        self.executable(tools / "python3", f"""
if [ "${{1##*/}}" = native.py ]; then
  echo hit >> "$LOG.native"
  printf '%064d\\n' 1
  exit 0
fi
if [ "${{2:-}}" = check ]; then touch "$XDG_CACHE_HOME/lookup"; fi
exec "{sys.executable}" "$@"
""")
        self.executable(tools / "cache-state", """
if [ -d "$WORK_ROOT/../pre-cache" ]; then echo present; else echo absent; fi >> "$LOG.cache"
""")
        self.executable(tools / "sync", 'cache-state\necho sync >> "$LOG.order"')
        (tools / "fixture-time").rename(tools / "real-time")
        self.executable(tools / "fixture-time", 'cache-state\nexec real-time "$@"')

    def test_preflight_check_recreates_tree_and_runs_both_modes_after_compile_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            env, pin, accept = self.fixture(root)
            (accept / "repos.jsonl").write_text(json.dumps({"repo": "fixture/test", "commit": pin}))
            tools = Path(env["TOOLS"])
            (tools / "go").rename(tools / "fixture-go")
            self.executable(tools / "go", """
if [ "$1" = list ]; then
  [ "$GOPROXY" = off ] && [ "$GOTOOLCHAIN" = local ] || exit 90
  [ ! -e "$GOCACHE/preflight" ] && [ ! -e extra.go ] || exit 91
  printf '%s\\n' "$GOCACHE" >>"$CACHE_LOG"
  touch "$GOCACHE/preflight"
  case "$3" in
    -export) touch extra.go; exit 2;;
    -export=false) ;;
    *) exit 92;;
  esac
fi
exec fixture-go "$@"
""")
            cache_log = root / "cache-log"
            env.update(WORK_ROOT=str(root / "work"), CACHE_LOG=str(cache_log), VXBENCH_TIME="/missing",
                       BENCH_PRESET="staticcheck")
            check = BENCH.with_name("bench_preflight.py")
            result = subprocess.run([sys.executable, check, "check", "fixture/test"], env=env,
                                    capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            row = json.loads(result.stdout)
            self.assertFalse(row["equal"])
            self.assertEqual(row["export"]["goListExitCode"], 2)
            self.assertEqual(row["no-export"]["goListExitCode"], 0)
            self.assertEqual(row["no-export"]["editFile"], "main.go")
            self.assertTrue(all(row[mode]["wallSeconds"] >= 0 for mode in ("export", "no-export")))
            caches = cache_log.read_text().splitlines()
            self.assertEqual(len(caches), 2)
            self.assertEqual(len(set(caches)), 2)

    def test_list_preflight_rejects_package_load_errors_even_when_go_exits_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            env, pin, accept = self.fixture(root)
            (accept / "repos.jsonl").write_text(json.dumps({"repo": "fixture/test", "commit": pin}))
            tools = Path(env["TOOLS"])
            (tools / "go").rename(tools / "fixture-go")
            self.executable(tools / "go", """
if [ "$1" = list ]; then
  [ "$3" = -export=false ] || exit 90
  case "$4" in -json=*,Error,DepsErrors,Incomplete) ;; *) exit 91;; esac
  touch "$LIST_RAN"
fi
exec fixture-go "$@"
""")
            out = root / "out"
            for field, value in (("Error", {"Err": "bad package"}),
                                 ("DepsErrors", [{"Err": "bad dependency"}]), ("Incomplete", True)):
                with self.subTest(field=field):
                    report = {"ImportPath": "example.com/broken", field: value}
                    marker = root / field
                    result = subprocess.run(["bash", BENCH, "fixture/test", "vxc", "1", "main"],
                                            env=dict(env, OUT=str(out), WORK_ROOT=str(root / "work"),
                                                     FIXTURE_PACKAGE_REPORT=json.dumps(report), LIST_RAN=str(marker)),
                                            capture_output=True, text=True, timeout=30)
                    self.assertTrue(marker.exists(), result.stdout + result.stderr)
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                    self.assertIn("Go package preflight failed offline", (out / "setup-error.txt").read_text())
                    logged = json.loads((out / "go-list.log").read_text())
                    self.assertEqual(logged["ImportPath"], report["ImportPath"])
                    self.assertEqual(logged[field], value)
                    self.assertFalse((out / "workload.json").exists())
                    self.assertFalse((out / "record.json").exists())

    def store_timings(self, root, live):
        timings = root / "baselines/golangci-lint-test/go/test/timings"
        timings.mkdir(parents=True)
        line = json.loads(live.read_text())
        if line["preflight"] is None:
            del line["preflight"]
        lines = [dict(line, run=i, jobId=f"job-{i}", runUrl="https://example/runs/1") for i in (1, 2, 3)]
        (timings / "1.jsonl").write_text("".join(json.dumps(r) + "\n" for r in lines))

    def test_pair_shares_only_the_untimed_cache_and_recreates_the_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            env, pin, accept = self.fixture(root)
            (accept / "repos.jsonl").write_text(json.dumps({"repo": "fixture/test", "commit": pin}))
            tools = Path(env["TOOLS"])
            work = root / "work"
            env.update(WORK_ROOT=str(work), BENCH_PRESET="staticcheck", BENCH_BASELINES=tmp)
            (tools / "go").rename(tools / "fixture-go")
            self.executable(tools / "go", """
if [ "$1" = list ]; then
  [ "$3" = -export ] || exit 90
  grep -q vxbench main.go && exit 1
  echo "$PWD $GOCACHE $(ls -A "$GOCACHE" | wc -l)" >> "$LOG.pre"
  touch "$GOCACHE/$VXBENCH_JOB_POSITION"
  echo preflight >> "$LOG.order"
fi
exec fixture-go "$@"
""")
            self.executable(tools / "fixture-time", """
if env | grep -q /pre-cache; then exit 1; fi
if [ "${3##*/}" = cold.time ]; then
  echo timed >> "$LOG.order"
  for d in "$GOCACHE" "$GOLANGCI_LINT_CACHE" "$XDG_CACHE_HOME" "$TMPDIR"; do
    test -d "$d" && test -z "$(ls -A "$d")" || exit 1
    echo "$d" >> "$LOG.cold"
    touch "$d/used"
  done
fi
echo "Elapsed (wall clock) time (h:mm:ss or m:ss): 0:01" >"$3"
shift 3
exec "$@"
""")
            self.executable(tools / "golangci-lint", """
for arg in "$@"; do
  case "$arg" in --output.json.path=*) echo '{"Issues":[]}' >"${arg#*=}";; esac
done
""")
            self.executable(tools / "vxlint", "echo '[]'")
            self.executable(tools / "staticcheck", "exit 0")
            self.track_pre_cache(tools)
            for kind, wave, count in (("tools", 1, 3), ("aa-staticcheck", 1, 2), ("tools", 2, 2)):
                with self.subTest(kind=kind, wave=wave):
                    out = root / f"{kind}-{wave}"
                    log = out / "log"
                    if wave == 2:
                        self.store_timings(root, root / "tools-1/golangci-main/record.json")
                    result = subprocess.run([BENCH.with_name("bench-pair.sh"), "fixture/test", str(wave), kind],
                                            env=dict(env, OUT=str(out), LOG=str(log), BENCH_REUSE="1" if wave == 2 else "0"),
                                            capture_output=True, text=True, timeout=30)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    stored = out / "golangci-stored/stored.json"
                    self.assertEqual(stored.exists(), wave == 2)
                    if stored.exists():
                        pointer = json.loads(stored.read_text())
                        self.assertEqual((pointer["status"], pointer["preflight"]), ("ok", None))
                    self.assertEqual(log.with_suffix(".pre").read_text().splitlines(),
                                     [f"{work}/tree {work}/pre-cache/gocache {i}" for i in range(count)])
                    self.assertEqual(log.with_suffix(".order").read_text().splitlines(), ["preflight", "sync", "timed"] * count)
                    cold = log.with_suffix(".cold").read_text().splitlines()
                    self.assertEqual(len(set(cold)), 4 * count)
                    records = [json.loads(p.read_text()) for p in out.glob("*/record.json")]
                    self.assertEqual(len(records), count)
                    self.assertEqual({r["native"] for r in records}, {"0" * 63 + "1"})
                    self.assertEqual({r["preflight"] for r in records}, {None})
                    self.assertEqual(log.with_suffix(".native").read_text().splitlines(), ["hit"])
                    self.assertTrue(all(r["noop"]["status"] == "ok" for r in records))
                    self.assertEqual(len({r["prep"]["workloadSha256"] for r in records}), 1)
                    self.assertFalse((work / "pre-cache").exists())
                    self.assertFalse((work / "tree").exists())
                    self.assertEqual(log.with_suffix(".cache").read_text().splitlines(),
                                     ["present"] * (4 * (count - 1)) + ["absent"] * 4)

    def test_read_only_files_from_previous_side_are_removed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            env, pin, accept = self.fixture(root)
            (accept / "repos.jsonl").write_text(json.dumps({"repo": "fixture/test", "commit": pin}))
            tree = root / "tree"
            stale = tree / "cache" / "stale"
            stale.parent.mkdir(parents=True)
            stale.touch(mode=0o444)
            stale.parent.chmod(0o555)
            env.update(OUT=str(root / "out"), WORK_ROOT=str(root / "work"), VXBENCH_TREE=str(tree),
                       FIXTURE_MODE="native", FIXTURE_HITS=str(root / "hits"))
            result = subprocess.run([BENCH, "fixture/test", "vxc", "1", "main"], env=env,
                                    capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertFalse(stale.exists())

    def test_pair_checks_the_prepared_workload_before_either_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            env, pin, accept = self.fixture(root)
            tools = Path(env["TOOLS"])
            self.executable(tools / "golangci-lint", """
if [ "$1" = run ]; then
  for arg in "$@"; do
    case "$arg" in --output.json.path=*) echo '{"Issues":[]}' >"${arg#*=}";; esac
  done
fi
""")
            env.update(BENCH_BASELINES=tmp, BENCH_REUSE="1", FIXTURE_MODE="native", FIXTURE_HITS=str(root / "hits"),
                       WORK_ROOT=str(root / "work"))
            self.track_pre_cache(tools)
            repo = {"repo": "fixture/test", "commit": pin, "env": {"GOMAXPROCS": "2"}}
            (accept / "repos.jsonl").write_text(json.dumps(repo))
            for wave in range(1, 5):
                out = root / f"out-{wave}"
                env["LOG"] = str(out / "log")
                if wave == 4:
                    env["FIXTURE_MODE"] = "configured"
                    configured = dict(repo, config=".golangci.yaml", configVersion="2")
                    (accept / "repos.jsonl").write_text(json.dumps(configured))
                result = subprocess.run(["bash", BENCH.with_name("bench-pair.sh"), "fixture/test", str(wave), "tools"],
                                        env=dict(env, OUT=str(out)), capture_output=True, text=True, timeout=30)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                live = out / "golangci-main/record.json"
                stored = out / "golangci-stored/stored.json"
                self.assertEqual(live.exists(), wave in (1, 4), result.stdout + result.stderr)
                self.assertEqual(stored.exists(), wave in (2, 3))
                with self.subTest(wave=wave):
                    earlier = ["present"] * 4 if live.exists() else []
                    self.assertEqual((out / "log.cache").read_text().splitlines(), earlier + ["absent"] * 4)
                if wave == 1:
                    self.store_timings(root, live)
                if stored.exists():
                    pointer = json.loads(stored.read_text())
                    self.assertEqual((pointer["status"], pointer["preflight"]), ("ok", "list"))
                    vx = json.loads((out / "vxc-main/record.json").read_text())
                    self.assertEqual(vx["jobOrder"], 1 if wave == 2 else 2)

            out = root / "out-5"
            (accept / "repos.jsonl").write_text(json.dumps(repo))
            env.update(OUT=str(out), LOG=str(out / "log"), FIXTURE_MODE="preflight", GITHUB_RUN_ID="77", GITHUB_RUN_ATTEMPT="2")
            result = subprocess.run(["bash", BENCH.with_name("bench-pair.sh"), "fixture/test", "5", "tools"],
                                    env=env, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("using 3 stored golangci-lint jobs", result.stdout)
            self.assertIn("Go package preflight failed", (out / "vxc-main/setup-error.txt").read_text())
            self.assertFalse((out / "vxc-main/record.json").exists())
            stored = out / "golangci-stored/stored.json"
            self.assertTrue(stored.exists(), result.stderr)
            pointer = json.loads(stored.read_text())
            self.assertEqual((pointer["status"], pointer["run"], pointer["jobId"]),
                             ("mismatch", 5, "77-2-r5-fixture__test-tools"))
            self.assertIn("missing vxc record", str(pointer["problems"]))
            plan = root / "plan.json"
            plan.write_text(json.dumps({"runs": 5, "repos": [dict(repo, slug="fixture__test")]}))
            parity = root / "parity.json"
            parity.write_text(json.dumps({"repos": [dict(repo, path="vxc-readthrough", verdict="identical")]}))
            args = ["--plan", plan, "--parity", parity]
            subprocess.run(["python3", BENCH.with_name("bench-aggregate.py"), "--records", out, "--out", root,
                            "--meta", tools / "META.json", *args], env={"PATH": env["PATH"]}, check=True,
                           capture_output=True, timeout=30)
            subprocess.run(["python3", BENCH.with_name("bench_stored.py"), "report", out, root, *args],
                           env={"PATH": env["PATH"]}, check=True, capture_output=True, timeout=30)
            row = json.loads((root / "bench-stored.json").read_text())["repos"][0]
            self.assertIn("wave 5: missing vxc record", str(row["problems"]))
            self.assertIn("aggregate missing", str(row["problems"]))
            self.assertIn("| fixture/test | Excluded | wave 5: missing vxc record", (root / "bench-report.md").read_text())

    def test_quick_peer_calls_are_counted_and_probes_are_not_fallback(self):
        with tempfile.TemporaryDirectory(prefix="vx bench ") as tmp:
            root = Path(tmp)
            env, pin, accept = self.fixture(root)
            timer = os.environ.get("VXBENCH_TIME", "/usr/bin/time")
            if os.access(timer, os.X_OK):
                env["VXBENCH_TIME"] = timer
            for mode, counts in (
                ("native", (0, 0)), ("probe", (1, 0)), ("fallback", (2, 1)),
                ("configured", (0, 0)), ("writes", None),
            ):
                with self.subTest(mode=mode):
                    repo = {"repo": "fixture/test", "commit": pin}
                    if mode == "configured":
                        repo.update(config=".golangci.yaml", configVersion="2")
                    (accept / "repos.jsonl").write_text(json.dumps(repo) + "\n")
                    out = root / f"out-{mode}"
                    hits = root / f"hits-{mode}"
                    result = subprocess.run(["bash", str(BENCH), "fixture/test", "vxc", "1", "main"],
                                            env=dict(env, FIXTURE_MODE=mode, FIXTURE_HITS=str(hits), OUT=str(out), WORK_ROOT=str(root / "work")),
                                            capture_output=True, text=True, timeout=30)
                    if counts is None:
                        self.assertNotEqual(result.returncode, 0)
                        self.assertIn("timed cold command modified", (out / "setup-error.txt").read_text())
                        self.assertFalse((out / "record.json").exists())
                        continue
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    record = json.loads((out / "record.json").read_text())
                    self.assertEqual(record["cold"]["status"], "ok", (out / "cold.stderr").read_text())
                    self.assertEqual(hits.read_text().splitlines(), ["original", "edited", "edited"])
                    self.assertEqual(record["prep"]["editFile"], "main.go")
                    self.assertEqual(len(record["prep"]["editSha256"]), 64)
                    for phase in ("cold", "edit", "noop"):
                        evidence = record[phase]
                        self.assertEqual(evidence["status"], "ok", evidence)
                        self.assertEqual((evidence["peerExecs"], evidence["peerLintRuns"]), counts)
                        self.assertEqual(evidence["delegated"], counts[1] > 0)

            (accept / "repos.jsonl").write_text(json.dumps({"repo": "fixture/test", "commit": pin}) + "\n")
            shared = root / "seed-shared"
            for order in (1, 2):
                with self.subTest(seeded=order):
                    out = root / f"out-seeded-{order}"
                    result = subprocess.run(
                        ["bash", str(BENCH), "fixture/test", "vxc", "2", "main"],
                        env=dict(env, FIXTURE_MODE="native", FIXTURE_HITS=str(root / f"hits-seeded-{order}"),
                                 OUT=str(out), WORK_ROOT=str(root / f"work-seeded-{order}"),
                                 VXBENCH_SEED=str(shared), VXBENCH_JOB_ID="job-7", VXBENCH_JOB_KIND="tools",
                                 VXBENCH_JOB_ORDER=str(order), TOOL_BUDGET_MIN="5"),
                        capture_output=True, text=True, timeout=30)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    record = json.loads((out / "record.json").read_text())
                    self.assertEqual((record["jobId"], record["jobKind"], record["jobOrder"]), ("job-7", "tools", order))
                    self.assertEqual(record["cold"]["status"], "ok")
                    self.assertEqual(self.run_git(shared / "repo", "rev-parse", "HEAD").strip(), pin)
                    self.assertEqual(self.run_git(shared / "repo", "status", "--porcelain", "--ignored"), "")
                    self.assertFalse((root / f"work-seeded-{order}").exists())
                    self.assertTrue((shared / "gomodcache").is_dir())
            self.assertIsNone(json.loads((root / "out-native" / "record.json").read_text())["jobId"])

    @staticmethod
    def run_git(root, *args):
        return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True).stdout

    @staticmethod
    def executable(path, body):
        path.write_text("#!/bin/sh\nset -eu\n" + body)
        path.chmod(0o755)


if __name__ == "__main__":
    unittest.main()

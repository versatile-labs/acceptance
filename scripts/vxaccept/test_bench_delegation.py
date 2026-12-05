#!/usr/bin/env python3
"""Exercise delegation evidence in the actual shell producer without network."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


BENCH = Path(__file__).with_name("bench.sh").resolve()


class BenchDelegation(unittest.TestCase):
    @unittest.skipUnless(os.access(os.environ.get("VXBENCH_TIME", "/usr/bin/time"), os.X_OK), "requires GNU time")
    def test_quick_peer_calls_are_counted_and_probes_are_not_fallback(self):
        with tempfile.TemporaryDirectory(prefix="vx bench ") as tmp:
            root = Path(tmp)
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
  "version ") echo "go version go1.27.3 linux/amd64";;
  "env GOVERSION") echo go1.27.3;;
  "tool compile") echo 'compile version go1.27.3';;
  "env GOROOT") echo /usr/local/go;;
  "env -json") printf '%s\\n' '{"GOVERSION":"go1.27.3","GOOS":"linux","GOARCH":"amd64"}';;
  "list -deps") printf '{"ImportPath":"example.com/fixture","Dir":"%s","GoFiles":["main.go"]}\\n' "$PWD";;
esac
""")
            self.executable(tools / "golangci-lint", 'case "$1" in version|--version) echo "golangci-lint 2.15.0";; esac\n')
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

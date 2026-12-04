"""The offline gate must preserve the effective project toolchain."""

import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest


class ToolchainGate(unittest.TestCase):
    def run_gate(self, selected, prepared="go1.27.4", compiler=None, cache_program=""):
        bench = Path(__file__).with_name("bench.sh").read_text()
        start = bench.index('effective_gover=$(cd "$workdir"')
        finish = bench.index('config_sha=', start)
        body = bench[start:finish]
        with TemporaryDirectory() as temp:
            work = Path(temp)
            fake = work / "go"
            fake.write_text("""#!/usr/bin/env bash
case "$2" in
  GOVERSION)
    if [ "$GOTOOLCHAIN" = local ]; then
      printf 'go1.27.3\\n'
    elif [ "$GOSUMDB" = off ]; then
      echo 'checksum database disabled' >&2
      exit 1
    else
      printf '%s\\n' "$GOTOOLCHAIN"
    fi;;
  compile) printf 'compile version go1.27.3\\n';;
  GOROOT) printf '%s\\n' "$TEST_SELECTED_ROOT";;
  GOCACHEPROG) printf '%s\\n' "$TEST_CACHE_PROGRAM";;
  *) exit 1;;
esac
""")
            fake.chmod(0o700)
            toolchain = work / "prepared"
            if prepared:
                exe = toolchain / "bin/go"
                exe.parent.mkdir(parents=True)
                exe.write_text(f"""#!/usr/bin/env bash
case "$1 $2" in
  "tool compile") printf "compile version %s\\n" "{compiler or prepared}";;
  "env GOVERSION") printf "%s\\n" "{prepared}";;
  "env GOCACHEPROG") printf '%s\\n' "$TEST_CACHE_PROGRAM";;
  *) exit 1;;
esac
""")
                exe.chmod(0o700)
            env = dict(os.environ, PATH=str(work)+":"+os.environ["PATH"], GOTOOLCHAIN=selected,
                       GOPROXY="https://invalid.test", GOSUMDB="sum.golang.org", TEST_SELECTED_ROOT=str(toolchain),
                       TEST_CACHE_PROGRAM=cache_program)
            args = ['bash','-c','workdir=$1; prep_fail() { printf "%s\\n" "$1" >&2; exit 1; };\n'
                    + body + '\nprintf "%s\\n" "$GOTOOLCHAIN" "$(go env GOVERSION)"\n','_',str(work)]
            return subprocess.run(args, env=env, cwd=work, capture_output=True, text=True, timeout=5)

    def test_newer_go_survives_cutting_off_network(self):
        result = self.run_gate("go1.27.4")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ["local", "go1.27.4"])

    def test_same_toolchain_keeps_runner_go(self):
        result = self.run_gate("local")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ["local", "go1.27.3"])

    def test_missing_prepared_executable_fails_before_workload(self):
        result = self.run_gate("go1.27.4", prepared=None)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("prepared Go executable is unavailable offline", result.stderr)

    def test_right_driver_with_wrong_compiler_fails_before_workload(self):
        result = self.run_gate("go1.27.4", compiler="go1.27.3")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("offline compiler differs from Go driver go1.27.4", result.stderr)

    def test_wrong_prepared_version_fails_before_workload(self):
        result = self.run_gate("go1.27.4", prepared="go1.27.3")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("offline Go version differs", result.stderr)

    def test_external_build_cache_fails_before_workload(self):
        for selected in ("local", "go1.27.4"):
            with self.subTest(selected=selected):
                result = self.run_gate(selected, cache_program="external-cache-test-value")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("external Go build cache (GOCACHEPROG)", result.stderr)
                self.assertNotIn("external-cache-test-value", result.stderr)

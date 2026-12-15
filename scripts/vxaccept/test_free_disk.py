import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest


class FreeDisk(unittest.TestCase):
    def test_cleanup_only_below_threshold(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "df").write_text("""#!/bin/sh
case "$*" in
  "--output=avail -B1 /") echo Avail; echo "  $SPACE"; exit "$STATUS";;
  "-h /") echo "disk report"; exit "$STATUS";;
  *) exit 1;;
esac
""")
            (root / "sudo").write_text('#!/bin/sh\necho "sudo $*"\n')
            for stub in root.iterdir():
                stub.chmod(0o755)
            gib = 1024 ** 3
            for space, minimum, status, cleanup, reason in (
                    (39 * gib, "", 0, True, "below"), (int(39.5 * gib), "", 0, True, "below"),
                    (40 * gib, "", 0, True, "below"), (60 * gib - 1, "", 0, True, "below"),
                    (60 * gib, "", 0, False, "skipping"), (86 * gib, "", 0, False, "skipping"),
                    (40 * gib, "40", 0, False, "skipping"),
                    (40 * gib, "41", 0, True, "below"), ("garbage", "", 0, True, "could not parse"),
                    (86 * gib, "", 1, True, "df failed")):
                with self.subTest(space=space, minimum=minimum, status=status):
                    env = dict(PATH=tmp + ":" + os.environ["PATH"], SPACE=str(space), STATUS=str(status),
                               FREE_DISK_MIN_GB=minimum)
                    result = subprocess.run([Path(__file__).resolve().parents[1] / "free-disk.sh"],
                                            env=env, capture_output=True, text=True, check=True)
                    self.assertEqual("sudo rm -rf /usr/share/dotnet" in result.stdout, cleanup)
                    self.assertIn(reason, result.stdout)
                    self.assertIn("disk report", result.stdout)
